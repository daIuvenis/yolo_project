from ultralytics import YOLO
from roboflow import Roboflow

rf = Roboflow(api_key="qinMCldGjPZYLr4cJJPH")
project = rf.workspace("testproj-g12xx").project("yupoo-detector-xrare")
version = project.version(9)
dataset = version.download("yolov8")


model = YOLO('yolov8s.pt')

results = model.train(
    data=f"{dataset.location}/data.yaml",
    epochs=100,
    imgsz=640,
    name='yupoo_detector_final'
)
