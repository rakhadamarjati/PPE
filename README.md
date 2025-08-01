<h1 style="text-align:center; font-weight:bold; color:red;">PPE Detection App</h1>

Streamlit web app for live detection of personal protective equipment (PPE). Built on top of a REST API made using FastAPI that provides CRUD operations for fine-tuning any YOLO model designated for object detection, real-time PPE detection, and user management.

![App Dashboard](p4_streamlit_dashboard.png)

---

## 🚀 Tech Stack

__Streamlit__ - For building the web app.

__FastAPI__ - For building the API.

__pydantic__ - For sending and validating requests to the API endpoints.

__ultralytics__ - For accessing and fine-tuning YOLO models.

__OpenCV__ - For live streaming and displaying PPE detections.

__PostgreSQL__ - Database for storing user and fine-tuning data.

__SQLAlchemy__ - For ORM and database interactions.

__pytest__ - For unit and integration testing.

__Docker__ - For containerization.

---

## ✨ Features

✅ Enables _fine-tuning of all YOLO models_ designated for object detection from ultralytics.

✅ _PPE detection in live video feed_ using any fine-tuned YOLO model.

✅ Streamlit web app for user-friendly interaction.

✅ User authentication with OAuth2 password flow.

✅ CRUD operations for fine-tuning and user management.

✅ Token-based authentication for API security.

✅ Dockerized for easy deployment.

---

## 📉 Experiment Results

Multiple experiments were conducted to fine-tune 2 different YOLO models (`YOLOv8n` and `YOLOv10n`) on the SH17 dataset with different combinations of hyperparameters. Due to limited computational resources, the experiments were run on a single NVIDIA GeForce GTX 1650 GPU with 4GB VRAM. YOLOv8n and YOLOv10n were chosen for their lightweight architecture and good performance on small datasets. Results of one of the experiments have been summarized below:

<table style="margin-left:auto; margin-right:auto; border-collapse:collapse;">
  <tr>
    <td colspan="8" style="text-align:center; font-weight:bold; font-size:24px; color:magenta;">YOLOv8n</td>
  </tr>
  <tr>
    <td colspan="8" style="text-align:center; font-weight:bold; font-size:20px; color:yellow;">Hyperparameters (Expt.: yolov8n_1)</td>
  </tr>
  <tr>
    <td style="text-align:center; color:limegreen; font-style:italic;">Epochs</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Batch Size</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">lr0 (Initial Learning Rate)</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">lr1 (Final Learning Rate)</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Patience (Early Stopping)</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">imgsz (Image Size)</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Batch Size</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Optimizer</td>
  </tr>
  <tr>
    <td style="text-align:center; color:cyan;">30</td>
    <td style="text-align:center; color:cyan;">16</td>
    <td style="text-align:center; color:cyan;">0.01</td>
    <td style="text-align:center; color:cyan;">0.01</td>
    <td style="text-align:center; color:cyan;">5</td>
    <td style="text-align:center; color:cyan;">640</td>
    <td style="text-align:center; color:cyan;">16</td>
    <td style="text-align:center; color:cyan;">auto</td>
  </tr>
</table>

<h3 style="text-align:center; font-weight:bold; font-size:20px; color:yellow;">Results</h3>

![Fine-tuning Results](p4_fine_tuning_results/yolov8n_1/results.png)

<table>
  <tr>
    <td colspan=5 style="text-align:center; font-weight:bold; font-size:20px; color:yellow;">Analysis of Plots</td>
  </tr>
  <tr>
    <td style="text-align:center; color:limegreen; font-style:italic;">Plot</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Significance</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Ideal Trend</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Observed Trend</td>
    <td style="text-align:center; color:limegreen; font-style:italic;">Conclusion</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">train/box_loss - <b>Bounding Box Regression Loss on Training Set</b></td>
    <td style="text-align:center; color:cyan;">Measures how well the predicted boxes align with the ground truth boxes.</td>
    <td style="text-align:center; color:cyan;">Steadily decreases, suggests that IOU is increasing.</td>
    <td style="text-align:center; color:cyan;">Steady decrease observed. Started at ~1.3, decreased to ~0.9 by the end.</td>
    <td style="text-align:center; color:cyan;">Model is learning to localize objects more accurately with each epoch.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">train/cls_loss - <b>Classification Loss on Training Set</b></td>
    <td style="text-align:center; color:cyan;">Measures how well the model predicts the correct object class.</td>
    <td style="text-align:center; color:cyan;">Steadily decreases, suggests that classification accuracy is improving.</td>
    <td style="text-align:center; color:cyan;">Steady decrease observed. Started at ~2.3, decreased to ~0.6 by the end.</td>
    <td style="text-align:center; color:cyan;">Model is learning to distinguish between object types.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">train/dfl_loss - <b>Distribution Focus Loss on Training Set</b></td>
    <td style="text-align:center; color:cyan;">Measures how well the model predicts the bins of bounding box coordinates, thus refining bounding box regression.</td>
    <td style="text-align:center; color:cyan;">Steadily decreases, suggests that the model is learning to predict coordinate bins more accurately.</td>
    <td style="text-align:center; color:cyan;">Steady decrease observed. Started at ~1.3, decreased to ~1.09 by the end.</td>
    <td style="text-align:center; color:cyan;">Model is improving its ability to predict bounding box coordinates.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">val/box_loss - <b>Bounding Box Regression Loss on Validation Set</b></td>
    <td style="text-align:center; color:cyan;">Same as train/box_loss, but on the validation set.</td>
    <td style="text-align:center; color:cyan;">Steadily decreases, suggests that the model is generalizing well to unseen data, following train/box_loss.</td>
    <td style="text-align:center; color:cyan;">Steady decrease observed. Started at ~1.2, decreased to ~1.03 by the end.</td>
    <td style="text-align:center; color:cyan;">Model is not overfitting, generalizing well to unseen data.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">val/cls_loss - <b>Classification Loss on Validation Set</b></td>
    <td style="text-align:center; color:cyan;">Same as train/cls_loss, but on the validation set.</td>
    <td style="text-align:center; color:cyan;">Steadily decreases, suggests that classification accuracy is improving on unseen data, following train/cls_loss.</td>
    <td style="text-align:center; color:cyan;">Steady decrease observed, started at ~1.4 decreased to ~0.7 by the end.</td>
    <td style="text-align:center; color:cyan;">Model is learning to classify objects correctly even on unseen data.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">val/dfl_loss - <b>Distribution Focus Loss on Validation Set</b></td>
    <td style="text-align:center; color:cyan;">Same as train/dfl_loss, but on the validation set.</td>
    <td style="text-align:center; color:cyan;">Steadily decreases, suggests that the model is learning to predict coordinate bins more accurately on unseen data, following train/dfl_loss.</td>
    <td style="text-align:center; color:cyan;">Steady decrease observed, started at ~1.3, decreased to ~1.1 by the end.</td>
    <td style="text-align:center; color:cyan;">Model is improving its ability to predict bounding box coordinates on unseen data.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">metrics/precision(B) - <b>Precision on Validation Set</b></td>
    <td style="text-align:center; color:cyan;">Measures the proportion of true positive detections out of all positive (true and false positives) detections. In other words, out of all predicted objects, how many were actually correct.</td>
    <td style="text-align:center; color:cyan;">Steadily increases, suggests that the model is becoming more precise in its predictions.</td>
    <td style="text-align:center; color:cyan;">Started at ~0.76, dropped to ~0.47, then unsteadily increased to ~0.6</td>
    <td style="text-align:center; color:cyan;">Model is adapting to the dataset, largely improving its precision, would need more epochs to stabilize.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">metrics/recall(B) - <b>Recall on Validation Set</b></td>
    <td style="text-align:center; color:cyan;">Measures the proportion of true positive detections out of all actual positive objects (true positives and false negatives). In other words, out of all actual objects, how many were correctly detected.</td>
    <td style="text-align:center; color:cyan;">Steadily increases, suggests that the model is becoming better at detecting true objects.</td>
    <td style="text-align:center; color:cyan;">Steady increase observed, started at ~0.23, then increased to ~0.48.</td>
    <td style="text-align:center; color:cyan;">Model is getting better at detecting relevant objects that are actually present in the images.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">metrics/mAP50(B) - <b>Mean Average Precision at IoU=0.5 on Validation Set</b></td>
    <td style="text-align:center; color:cyan;">Measures the average precision across all classes at an IoU threshold of 0.5.</td>
    <td style="text-align:center; color:cyan;">Steadily increases, suggests that the model is improving its overall detection quality.</td>
    <td style="text-align:center; color:cyan;">Steady increase observed, started at ~0.25, then increased to ~0.5.</td>
    <td style="text-align:center; color:cyan;">Model is improving its overall detection performance, would need more epochs to stabilize.</td>
  </tr>
  <tr>
    <td style="text-align:center; color:orange;">metrics/mAP50-95(B) - <b>Mean Average Precision at IoU=0.5-0.95 on Validation Set</b></td>
    <td style="text-align:center; color:cyan;">Measures the average precision across all classes at IoU thresholds from 0.5 to 0.95.</td>
    <td style="text-align:center; color:cyan;">Steadily increases, suggests that the model is improving its overall detection quality across multiple IoU thresholds.</td>
    <td style="text-align:center; color:cyan;">Steady increase observed, started at ~0.15, then increased to ~0.3.</td>
    <td style="text-align:center; color:cyan;">Model is improving its overall detection performance across multiple IoU thresholds, would need more epochs to stabilize.</td>
  </tr>  
</table>

Despite the noticeable fluctuations in precision, __the general trend of the metrics is positive__, which is further supported by the trends in losses, especially the steady decrease in validation losses. This indicates that __the model is learning and improving its performance over time__, even if it is not yet fully stabilized. The model is adapting to the dataset, and __with more epochs, it is expected to further improve its performance and stabilize the metrics.__ For a lightweight model like `YOLOv8n`, this is a good result, especially considering the limited computational resources available. __This can be set as a basline for further experiments with different hyperparameters or larger models__ like `YOLOv10n`, `YOLO11n`, etc. which can be expected to yield better results.

---

## 🛠 Setup & Installation

__1. Clone the repository -__

> git clone https://github.com/F1894125/p4_ppe_detection.git<br>
> cd p4_ppe_detection

__2. Download the SH17 dataset -__

Download the SH17 dataset for PPE Detection from [here](https://www.kaggle.com/datasets/mugheesahmad/sh17-dataset-for-ppe-detection).

Create a subdirectory named `sh17` inside `p4_ppe_detection/p4_datasets` and extract the contents of the downloaded dataset into this directory.

__3. Download and edit the dataset configuration file -__

Move inside the `p4_ppe_detection/p4_datasets/sh17` directory and curl the dataset configuration file:
> curl https://raw.githubusercontent.com/ahmadmughees/SH17dataset/kaggle/sh17_kaggle.yaml -o dataset_config.yaml

Edit `dataset_config.yaml` as follows:
- Set `path` to `p4_datasets/sh17`
- Set `train` to `train_files_paths.txt`
- Set `val` to `val_files_paths.txt`

Then save the file.

__4. Build the Docker images and containers -__

Move back to the root directory of the project (`p4_ppe_detection`) and run:
> docker compose up --build

This will build the API, Streamlit, and PostgreSQL containers in a shared network.

Once the containers are up and running, they will be accessible at:
- API container: `localhost:8000`
- App container: `localhost:8501`

The API docs can be explored at:
- `localhost:8000/docs` (For Swagger UI - _recommended_)
- `localhost:8000/redoc` (For ReDoc)

---

## 🌐 App Usage

First, create a user through the `Create a User`. Then, log in by providing the __user email__ in the __username__ field and the password in the password field. After successful logic, all the other features will be available.

__N.B.__ PPE detection will only work if the containers are built on a Linux system, as containers cannot access the host's webcam directly in Windows or MacOS. To use the app on Windows or MacOS, a stream transfer system needs to be implemented to send the live video feed inside the API container. Upon doing so, the logic for live detection will have to be modified to use the frames received from the stream instead of the webcam feed. Alternatively, you can use a virual machine with a Linux distro to run the app.

---

## 📌 Future Improvements

⬆️ Add a logging system to save potentially hazardous detections such as hands (indicating no gloves) or faces (indicating no mask).

⬆️ Implement a stream transfer system to send the live video feed inside the API container, since containers cannot access the host's webcam directly.

⬆️ Fine-tune the YOLO models on a more diverse and larger dataset to detect more PPE items with improved performance.

⬆️ Add an alerting system to notify users when PPE is not detected in the live feed and for critical situations.

⬆️ Implement a CI/CD pipeline(GitHub Actions/Jenkins) for automated re-training of models, cloud deployment, and testing.

⬆️ Add more test cases to improve the robustness of the app.

---

## 👨🏻‍💻 Author

__From the keyboard of Angsh, with a lot of head and heart.__

If you found this project helpful, consider giving it a ⭐ on GitHub and sharing your thoughts! If you have ideas for a new project, I'm open to collaborate!
Feel free to reach out to me on [LinkedIn](https://www.linkedin.com/in/dipangshuman).