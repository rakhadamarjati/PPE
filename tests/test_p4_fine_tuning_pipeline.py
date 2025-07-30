import pytest
from unittest.mock import MagicMock, patch, mock_open
from p4_src.p4_fine_tuning.p4_fine_tuning_pipeline import YOLOFineTuning
import os

@pytest.fixture(scope="function")
def initialize_YOLOFineTuning():
    """Fixture to initialize YOLOFineTuning with a mock logger."""
    logger = MagicMock()

    return YOLOFineTuning(logger=logger)

@patch("builtins.open", new_callable=mock_open)
@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.os.path.exists")
@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.CONFIG")
def test_construct_file_paths(mock_config, mock_exists, mock_open, initialize_YOLOFineTuning):
    """Test to ensure construct_file_paths is called successfully."""
    mock_config_dict = {
        "paths": {
            "p4_train_files_list": "mock_train_files.txt",
            "p4_val_files_list": "mock_val_files.txt"
        }
    }

    # When "paths" of CONFIG is accessed by "CONFIG["paths"]", the __getitem__ is called with the key "paths".
    # The call to CONFIG["paths"] is intercepted by mock_config and its __getitem__ method returns the mock_config_dict.
    # The subsequent access to CONFIG["paths"]["p4_train_files_list"] and CONFIG["paths"]["p4_val_files_list"] will return the respective values from mock_config_dict.
    mock_config.__getitem__.side_effect = lambda key: mock_config_dict.get(key)


    mock_exists_dict = {
        "mock_train_files.txt": True,
        "mock_val_files.txt": True,
        "p4_datasets/sh17/mock_train_files_paths.txt": False,
        "p4_datasets/sh17/mock_val_files_paths.txt": False
    }

    # Calls to exists() like "os.path.exists(path)" will be intercepted by mock_exists.
    # mock_exists will return the boolean value from mock_exists_dict based on the path provided.
    # If the path exists in mock_exists_dict, it returns True; otherwise, by default, if the key is not found, it returns False.
    mock_exists.side_effect = lambda path: mock_exists_dict.get(path, False)

    
    mock_file_handles = {
        "mock_train_files.txt": MagicMock(),
        "p4_datasets/sh17/mock_train_files_paths.txt": MagicMock(),
        "mock_val_files.txt": MagicMock(),
        "p4_datasets/sh17/mock_val_files_paths.txt": MagicMock(),
    }

    for handle in mock_file_handles.values():
        handle.__enter__.return_value = handle

    mock_file_handles["mock_train_files.txt"].readlines.return_value = ["mock_train_image1\n", "mock_train_image2\n"]
    mock_file_handles["mock_val_files.txt"].readlines.return_value = ["mock_val_image1\n", "mock_val_image2\n"]

    mock_open.side_effect = lambda file, mode='r', *args, **kwargs: mock_file_handles[file]


    yolo_fine_tuning: YOLOFineTuning = initialize_YOLOFineTuning
    yolo_fine_tuning.construct_file_paths()

    expected_open_calls = [
        (("mock_train_files.txt", 'r'), {}),
        (("p4_datasets/sh17/mock_train_files_paths.txt", 'w'), {}),
        (("mock_val_files.txt", 'r'), {}),
        (("p4_datasets/sh17/mock_val_files_paths.txt", 'w'), {})
    ] # Empty dict is the placeholder for keyword arguments like 'encoding'.
    # The dict is necessary as the canonical form of unittest.mock's call is (args, kwargs).
    mock_open.assert_has_calls(expected_open_calls)
    assert mock_open.call_count == 4

    mock_file_handles["mock_train_files.txt"].readlines.assert_called_once()
    mock_file_handles["mock_val_files.txt"].readlines.assert_called_once()

    expected_train_paths = [
        "p4_datasets/sh17/images/mock_train_image1\n",
        "p4_datasets/sh17/images/mock_train_image2\n"
    ]
    mock_file_handles["p4_datasets/sh17/mock_train_files_paths.txt"].writelines.assert_called_once_with(expected_train_paths)

    expected_val_paths = [
        "p4_datasets/sh17/images/mock_val_image1\n",
        "p4_datasets/sh17/images/mock_val_image2\n"
    ]
    mock_file_handles["p4_datasets/sh17/mock_val_files_paths.txt"].writelines.assert_called_once_with(expected_val_paths)
    

@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.YOLO")
def test_fine_tune_yolo_model(mock_yolo_class, initialize_YOLOFineTuning):
    """Test to ensure fine_tune_yolo_model is called successfully."""
    # Mocking the train method of the YOLO model to simulate fine-tuning.
    mock_yolo_class.return_value.train.return_value = "Fine-tuning completed successfully."

    yolo_fine_tuning: YOLOFineTuning = initialize_YOLOFineTuning
    
    training_params = {
        "data": "mock_dataset_config.yaml",
        "epochs": 30,
        "device": "mock_device",
        "imgsz": 640,
        "patience": 5,
        "project": "mock_project_dir",
        "name": "mock_run_name"
    }
    yolo_fine_tuning.fine_tune_yolo_model(model_name="yolov8n.pt", training_params=training_params)

    mock_yolo_class.assert_called_once_with(model="yolov8n.pt")
    mock_yolo_class.return_value.train.assert_called_once_with(**training_params)

@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.YOLO")
@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.cv.VideoCapture")
@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.cv.flip")
@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.cv.imshow")
@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.cv.waitKey")
@patch("p4_src.p4_fine_tuning.p4_fine_tuning_pipeline.cv.destroyAllWindows")
def test_detect_ppe(mock_destroyAllWindows,
                    mock_waitKey,
                    mock_imshow,
                    mock_flip,
                    mock_VideoCapture,
                    mock_YOLO_class,
                    initialize_YOLOFineTuning):
    """Test to ensure detect_ppe is called successfuly."""
    mock_VideoCapture.return_value.read.return_value = (True, "mock_frame")

    mock_flip.return_value = "flipped_frame"

    mock_detection_results = MagicMock()
    mock_detection_results.plot.return_value = "annotated_frame"
    mock_YOLO_class.return_value.return_value = [mock_detection_results]

    mock_imshow.return_value = None

    mock_waitKey.return_value = ord('q')

    mock_VideoCapture.return_value.release.return_value = None

    mock_destroyAllWindows.return_value = None


    yolo_fine_tuning: YOLOFineTuning = initialize_YOLOFineTuning
    yolo_fine_tuning.detect_ppe(model_name="yolov8n_1")


    mock_YOLO_class.assert_called_once_with(os.path.join("p4_fine_tuning_results", "yolov8n_1", "weights", "best.pt"))
    mock_VideoCapture.assert_called_once_with(0)
    mock_VideoCapture.return_value.read.assert_called_once()
    mock_flip.assert_called_once_with(src="mock_frame", flipCode=1)
    mock_YOLO_class.return_value.assert_called_once_with("flipped_frame")
    mock_detection_results.plot.assert_called_once()
    mock_imshow.assert_called_once_with("PPE Detection", "annotated_frame")
    mock_waitKey.assert_called_once_with(20)
    mock_VideoCapture.return_value.release.assert_called_once()
    mock_destroyAllWindows.assert_called_once()