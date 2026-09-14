# Ultralytics YOLO 🚀, GPL-3.0 license
import sys
import os
from pathlib import Path
myapp_dir = Path(__file__).resolve().parent.parent.parent.parent
if str(myapp_dir) not in sys.path:
    sys.path.insert(0, str(myapp_dir))
import hydra
import torch
from ultralytics.yolo.engine.predictor import BasePredictor
from ultralytics.yolo.utils import DEFAULT_CONFIG, ROOT, ops
from ultralytics.yolo.utils.checks import check_imgsz
from ultralytics.yolo.utils.plotting import Annotator, colors, save_one_box
import time
from pathlib import Path
import cv2
import calendar
import time

import os
class DetectionPredictor(BasePredictor):
    
    
    def process_detected_frame(self, im0, det):
        c = int(det[0, 5])  # Get the class of the detected object (number plate)
        xyxy = det[0, :4].cpu().numpy()  # Get the bounding box coordinates
        
        x1, y1, x2, y2 = xyxy
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
        
        # Crop the detected number plate
        number_plate_roi = im0[y1:y2, x1:x2].copy()
        
        label = f'{self.model.names[c]} {det[0, 4]:.2f}'
        
        frame_with_box = im0.copy()  # Create a copy of the original frame
        save_one_box(xyxy, frame_with_box)  # Draw bounding box on the frame
        self.annotator.box_label(xyxy, label)  # Annotate the bounding box
        print('hello')
        
        # Extract text using Tesseract OCR
        # extracted_text = pytesseract.image_to_string(number_plate_roi)
        
        return frame_with_box, number_plate_roi

    def get_annotator(self, img):
        return Annotator(img, line_width=self.args.line_thickness, example=str(self.model.names))

    def preprocess(self, img):
        img = torch.from_numpy(img).to(self.model.device)
        img = img.half() if self.model.fp16 else img.float()  # uint8 to fp16/32
        img /= 255  # 0 - 255 to 0.0 - 1.0
        return img

    def postprocess(self, preds, img, orig_img):
        preds = ops.non_max_suppression(preds,
                                        self.args.conf,
                                        self.args.iou,
                                        agnostic=self.args.agnostic_nms,
                                        max_det=self.args.max_det)

        for i, pred in enumerate(preds):
            shape = orig_img[i].shape if self.webcam else orig_img.shape
            pred[:, :4] = ops.scale_boxes(img.shape[2:], pred[:, :4], shape).round()

        return preds
    
    def write_results(self, idx, preds, batch):
         

        p, im, im0 = batch
        log_string = ""
        if len(im.shape) == 3:
            im = im[None]  # expand for batch dim
        self.seen += 1
        im0 = im0.copy()
        if self.webcam:  # batch_size >= 1
            log_string += f'{idx}: '
            frame = self.dataset.count
        else:
            frame = getattr(self.dataset, 'frame', 0)

        self.data_path = p
        self.txt_path = str(self.save_dir / 'labels' / p.stem) + ('' if self.dataset.mode == 'image' else f'_{frame}')
        log_string += '%gx%g ' % im.shape[2:]  # print string
        self.annotator = self.get_annotator(im0)

        det = preds[idx]
        # if len(det) == 0: 
        #     return 'not a number plate'
        
        # Process the detected frame and crop the number plate
        frame_with_box = []
        if len(det) != 0: 
            frame_with_box, number_plate_roi = self.process_detected_frame(im0, det)

        # Save the processed frame as a JPEG image
        save_dir = Path("captured_frames")
        save_dir.mkdir(exist_ok=True)
        image_filename = save_dir / f'frame_{time.time()}.jpg'
        if len(det) != 0: 
            cv2.imwrite(str(image_filename), frame_with_box)
 
        # print('Timestamp:', timestamp)
        # Save the cropped number plate as an image
        number_plate_dir = myapp_dir / "static" / "images" / "captured_number_plates"
        number_plate_dir.mkdir(parents=True, exist_ok=True)
        try:
            for file in os.listdir(number_plate_dir):
                path_to_file = os.path.join(number_plate_dir, file)
                if os.path.isfile(path_to_file):
                    os.remove(path_to_file)
        except Exception as e:
            print("Directory cleanup error:", e)

        print('__________________')
        print(det)
        print('__________________')
        if len(det) != 0 and 'number_plate_roi' in locals():
            number_plate_filename = number_plate_dir / f"{calendar.timegm(time.gmtime())}.jpg"
            cv2.imwrite(str(number_plate_filename), number_plate_roi)
        
        # Stop the program
        sys.exit(0)

    def write_results_video(self, idx, preds, batch):
        p, im, im0 = batch
        log_string = ""
        if len(im.shape) == 3:
            im = im[None]  # expand for batch dim
        self.seen += 1
        im0 = im0.copy()
        if self.webcam:  # batch_size >= 1
            log_string += f'{idx}: '
            frame = self.dataset.count
        else:
            frame = getattr(self.dataset, 'frame', 0)

        self.data_path = p
        # save_path = str(self.save_dir / p.name)  # im.jpg
        self.txt_path = str(self.save_dir / 'labels' / p.stem) + ('' if self.dataset.mode == 'image' else f'_{frame}')
        log_string += '%gx%g ' % im.shape[2:]  # print string
        self.annotator = self.get_annotator(im0)

        det = preds[idx]
        self.all_outputs.append(det)
        if len(det) == 0:
            return log_string
        for c in det[:, 5].unique():
            n = (det[:, 5] == c).sum()  # detections per class
            log_string += f"{n} {self.model.names[int(c)]}{'s' * (n > 1)}, "
        # write
        gn = torch.tensor(im0.shape)[[1, 0, 1, 0]]  # normalization gain whwh
        for *xyxy, conf, cls in reversed(det):
            if self.args.save_txt:  # Write to file
                xywh = (ops.xyxy2xywh(torch.tensor(xyxy).view(1, 4)) / gn).view(-1).tolist()  # normalized xywh
                line = (cls, *xywh, conf) if self.args.save_conf else (cls, *xywh)  # label format
                with open(f'{self.txt_path}.txt', 'a') as f:
                    f.write(('%g ' * len(line)).rstrip() % line + '\n')

            if self.args.save or self.args.save_crop or self.args.show:  # Add bbox to image
                c = int(cls)  # integer class
                label = None if self.args.hide_labels else (
                    self.model.names[c] if self.args.hide_conf else f'{self.model.names[c]} {conf:.2f}')
                self.annotator.box_label(xyxy, label, color=colors(c, True))
            if self.args.save_crop:
                imc = im0.copy()
                save_one_box(xyxy,
                             imc,
                             file=self.save_dir / 'crops' / self.model.model.names[c] / f'{self.data_path.stem}.jpg',
                             BGR=True)

        return log_string


@hydra.main(version_base=None, config_path=str(DEFAULT_CONFIG.parent), config_name=DEFAULT_CONFIG.name)
def predict(cfg):
    cfg.model = cfg.model or "yolov8n.pt"
    cfg.imgsz = check_imgsz(cfg.imgsz, min_dim=2)  # check image size
    cfg.source = cfg.source if cfg.source is not None else ROOT / "assets"
    predictor = DetectionPredictor(cfg)
    predictor()


if __name__ == "__main__":
    predict()
