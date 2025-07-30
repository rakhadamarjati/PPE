import os
os.environ["ULTRALYTICS_DATASETS_DIR"] = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))

from p4_src.p4_utils.p4_logger import setup_logger
from p4_src.p4_src_config.p4_src_config_loader import CONFIG
import cv2 as cv
from ultralytics import YOLO
import pprint


class YOLOFineTuning:
    def __init__(self, logger = None):
        """
        Initializes YOLOFineTuning.

        Args:
            logger (logging.Logger): Logger instance to create training logs.
        """
        self.logger = logger

        if self.logger is None:
            raise Exception(f"\n\nLogger object not found (type: {type(self.logger)}), pass a valid logger object.")
        self.logger.info("Valid logger object received, pipeline execution in process.")


    def construct_file_paths(self):
        """
        Constructs a .txt file containing paths of files in the train and test split.
        """
        try:
            required_file_paths = [CONFIG["paths"]["p4_train_files_list"], CONFIG["paths"]["p4_val_files_list"]]
            
            # Iterating over all the .txt files containing file names for their respective dataset splits (e.g., "train_files.txt").
            for file_path in required_file_paths:
                # Checking if the .txt files containing file names are present in the designated directory or not.
                if not os.path.exists(file_path):
                    self.logger.error(f"'{file_path.split('/')[-1]}' not found in p4_datasets.")
                    raise Exception(f"'{file_path.split('/')[-1]}' not found in p4_datasets.")
                
                # Retrieving the name of the split (e.g., "train_files", "test_files").
                dataset_split = file_path.split('/')[-1].split('.')[0]
                
                # Checking if .txt files containing the file paths already exist or not.
                if os.path.exists(f"p4_datasets/sh17/{dataset_split}_paths.txt"):
                    self.logger.info(f"'{dataset_split}_paths.txt' already exists.")
                    continue
                
                # Iterating over file names, constructing respective paths, and adding them to an empty list.
                file_paths_list = list[str]()
                with open(file_path, 'r') as file:
                    for file_name in file.readlines():
                        file_name = file_name.strip()
                        file_paths_list.append("p4_datasets/sh17/images/" + file_name + "\n")
                
                # Writing the list of paths to a new .txt file for that particular dataset split.
                with open(f"p4_datasets/sh17/{dataset_split}_paths.txt", 'w') as file:
                    file.writelines(file_paths_list)
                
                self.logger.info(f"\n'{dataset_split}_paths.txt' created successfully.")
        
        except Exception as e:
            self.logger.error(f"Error occurred while creating file paths:\n{e}")
            raise Exception(f"Error occurred while creating file paths:\n{e}")
    

    def fine_tune_yolo_model(self, model_name: str, training_params: dict):
        """
        Fine-tunes a particular pre-trained YOLO model provided in ultralytics.

        Args:
            model_name (str): Name or path of the YOLO model that will be fine-tuned (e.g., yolov8n.pt).
            training_params (dict): Dictionary containing training parameters that will be used to configure a fine-tuning run.
        """
        try:
            yolo_model = YOLO(model=model_name)
            yolo_model.train(**training_params)

            self.logger.info(f"'{model_name}' successfully fine-tuned. Training parameters:\n{pprint.pformat(training_params)}")
        
        except Exception as e:
            self.logger.error(f"Error occurred while file-tuning:\n{e}")
            raise Exception(f"Error occurred while fine-tuning:{e}")
        
    
    def detect_ppe(self, model_name: str):
        """
        Detects PPE in a live video stream.

        Args:
            model_name (str): Name or path of the fine-tuned model which is to be used for PPE detection.
        """
        try:
            # Constructs path of the fine-tuned model from model_name.
            model_path = os.path.join("p4_fine_tuning_results", model_name, "weights", "best.pt")
            yolo_model = YOLO(model_path)
            
            capture = cv.VideoCapture(0)

            while True:
                isTrue, frame =  capture.read() # 'isTrue' is set to 'True' if a frame is read succsesfully.
                if not isTrue:
                    self.logger.error("Livestream ended or failed to read the frame.")
                    raise Exception("Livestream ended or failed to read the frame.")
                    break
                
                frame = cv.flip(src=frame, flipCode=1)
                detection_results = yolo_model(frame) # Detects any PPE in the frame passed, returns a list of Detection objects.
                annotated_frame = detection_results[0].plot() # Returns a copy of the frame with annotations over the detected PPE.
                # Annotations include class labels, bounding boxes, and confidence score (for a detection-only model).

                cv.imshow("PPE Detection", annotated_frame)

                if cv.waitKey(20) & 0xFF == ord('q'): # Masking the higher bits of the ASCII value returned by waitKey(), keeping only the lower 8 bits.
                    break
            
            capture.release()
            cv.destroyAllWindows()
            self.logger.info("PPE detection run successfully completed.")
            self.logger.info("PPE detection pipeline successfully executed.")
        
        except Exception as e:
            self.logger.error(f"Error occurred during PPE detection:\n{e}")
            raise Exception(f"Error occurred during PPE detection:\n{e}")

            
if __name__ == "__main__":
    logger = setup_logger("p4_fine_tuning_pipeline")

    yolo_fine_tuning = YOLOFineTuning(logger)

    # yolo_fine_tuning.construct_file_paths()

    # training_params = {
    #     "data": CONFIG["paths"]["p4_dataset_config"],
    #     "epochs": 30,
    #     "device": "cuda",
    #     "imgsz": 640,
    #     "patience": 5,
    #     "project": CONFIG["paths"]["p4_fine_tuning_results_dir"],
    #     "name": "yolov10n_1"
    # }
    # yolo_fine_tuning.fine_tune_yolo_model(
    #     model_name=r"yolov10n.pt",
    #     training_params=training_params
    # )

    yolo_fine_tuning.detect_ppe(model_name="yolov8n_1")