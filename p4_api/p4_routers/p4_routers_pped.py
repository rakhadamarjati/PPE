from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from p4_src.p4_utils.p4_logger import setup_logger
from p4_src.p4_fine_tuning.p4_fine_tuning_pipeline import YOLOFineTuning
from p4_src.p4_src_config import p4_src_config_loader
from p4_api.p4_api_config import p4_api_config_loader
from p4_api import p4_schemas, p4_OAuth2
from p4_dbs import p4_api_db
from sqlalchemy.orm import Session
import pandas as pd
import os
import base64
import shutil

pped_router = APIRouter(
    tags=["PPE Detection"]
)

logger = setup_logger("p4_routers_pped")
yolo_fine_tuning = YOLOFineTuning(logger)

@pped_router.post("/fine_tune", status_code=status.HTTP_201_CREATED, response_class=JSONResponse)
def fine_tune(ft_params: p4_schemas.FineTuningRequest,
              db_session: Session = Depends(p4_api_db.get_session),
              get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    existing_hps = db_session.query(p4_api_db.FineTuningData).filter_by(
        run_name=ft_params.run_name,
        model_name=ft_params.model_name,
        epochs=ft_params.epochs,
        device=ft_params.device,
        imgsz=ft_params.imgsz,
        patience=ft_params.patience
    ).first()

    if existing_hps:
        logger.error(f"Fine-tuning already performed with passed hyperparameters.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Fine-tuning already performed with passed parameters."
        )
    logger.info("Unique parameters received for fine-tuning, commencing run...")
    
    yolo_fine_tuning.construct_file_paths()

    params_dict = {
        "data": p4_src_config_loader.CONFIG["paths"]["p4_dataset_config"],
        "epochs": ft_params.epochs,
        "device": ft_params.device,
        "imgsz": ft_params.imgsz,
        "patience": ft_params.patience,
        "project": p4_src_config_loader.CONFIG["paths"]["p4_fine_tuning_results_dir"],
        "name": ft_params.run_name
    }

    yolo_fine_tuning.fine_tune_yolo_model(model_name=ft_params.model_name, training_params=params_dict)

    ft_params_df = pd.DataFrame({
        "run_name": [ft_params.run_name],
        "model_name": [ft_params.model_name],
        "epochs": [ft_params.epochs],
        "device": [ft_params.device],
        "imgsz": [ft_params.imgsz],
        "patience": [ft_params.patience],
        "user_email": [ft_params.user_email]
    })

    plots = {}
    for plot in ["confusion_matrix.png", "BoxPR_curve.png", "results.png"]:
        plot_path = os.path.join(p4_src_config_loader.CONFIG["paths"]["p4_fine_tuning_results_dir"], ft_params.run_name, plot)
        with open(plot_path, "rb") as img:
            img_bytes = img.read()
            img_base64 = base64.b64encode(img_bytes).decode("utf-8")
            plot_name = plot.split('.')[0]
            plots[plot_name] = img_base64
    logger.info("Plots of fine-tuning results converted to Base64 string.")

    jinja_templates = Jinja2Templates(directory=p4_api_config_loader.CONFIG["paths"]["p4_jinja_templates_dir"])
    rendered_html = jinja_templates.get_template("p4_ft_res_template.html").render(
        run_details = ft_params_df.to_html(index=False, escape=False),
        conf_mat = plots["confusion_matrix"],
        pr_plot = plots["BoxPR_curve"],
        results_plot = plots["results"]
    )

    with open(os.path.join(p4_api_config_loader.CONFIG["paths"]["p4_html_files_dir"], "p4_ft_results.html"), 'w', encoding='utf-8') as file:
        file.write(rendered_html)
    logger.info(f"Results of fine-tuning run '{ft_params.run_name}' written successfully to HTML file.")

    new_run_entry = p4_api_db.FineTuningData(
        run_name = ft_params.run_name,
        model_name = ft_params.model_name,
        epochs = ft_params.epochs,
        device = ft_params.device,
        imgsz = ft_params.imgsz,
        patience = ft_params.patience,
        user_email = ft_params.user_email
    )
    db_session.add(new_run_entry)
    db_session.commit()
    logger.info(f"Fine-tuning run '{ft_params.run_name}' completed successfully.")

    return {"fine_tuning_results": "localhost:8000/tables/p4_ft_results.html"}


@pped_router.post("/detect_ppe", status_code=status.HTTP_200_OK, response_class=JSONResponse)
def detect_ppe(run_name: p4_schemas.RunRequest,
               db_session: Session = Depends(p4_api_db.get_session),
               get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    existing_run = db_session.query(p4_api_db.FineTuningData).filter(p4_api_db.FineTuningData.run_name == run_name.run_name).first()

    if existing_run is None:
        logger.error(f"Run '{run_name.run_name}' not found.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Run '{run_name.run_name}' not found."
        )
    
    yolo_fine_tuning.detect_ppe(model_name=run_name.run_name)

    return {"detect_ppe": "PPE detection in progress, press 'q' to exit."}


@pped_router.get("/all_ft_runs", status_code=status.HTTP_200_OK, response_class=JSONResponse)
def all_ft_runs(db_session: Session = Depends(p4_api_db.get_session),
                get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    all_runs = db_session.query(p4_api_db.FineTuningData).all()

    if not all_runs:
        logger.error(f"No fine-tuning runs have been performed.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No fine-tuning runs have been performed."
        )
    
    all_runs_html = pd.DataFrame(
        [run.__dict__ for run in all_runs]
    ).drop(columns=["_sa_instance_state"]).to_html(index=False, escape=False)

    jinja_templates = Jinja2Templates(directory=p4_api_config_loader.CONFIG["paths"]["p4_jinja_templates_dir"])
    rendered_html = jinja_templates.get_template("p4_all_runs_template.html").render(
        all_runs_html=all_runs_html
    )

    with open(os.path.join(p4_api_config_loader.CONFIG["paths"]["p4_html_files_dir"], "p4_all_runs.html"), 'w', encoding="utf-8") as file:
        file.write(rendered_html)
    logger.info("All fine-tuning run details written successfully to HTML file.")

    return {"all_runs": "localhost:8000/tables/p4_all_runs.html"}


@pped_router.delete("/delete_run", status_code=status.HTTP_204_NO_CONTENT)
def delete_run(run_name: p4_schemas.RunRequest,
               db_session: Session = Depends(p4_api_db.get_session),
               get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    existing_run = db_session.query(p4_api_db.FineTuningData).filter(p4_api_db.FineTuningData.run_name == run_name.run_name).first()

    if existing_run is None:
        logger.error(f"Run '{run_name.run_name}' not found.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Run '{run_name.run_name}' not found."
        )
    
    run_path = os.path.join(p4_src_config_loader.CONFIG["paths"]["p4_fine_tuning_results_dir"], run_name.run_name)
    shutil.rmtree(run_path)

    db_session.delete(existing_run)
    db_session.commit()
    logger.info(f"Run '{run_name.run_name}' deleted successfully.")