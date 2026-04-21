import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import os

# TextileNet Fabric Labels (27 Classes)
FABRIC_LABELS = [
    "Brocade", "Canvas", "Chambray", "Chenille", "Chiffon", 
    "Corduroy", "Crepe", "Damask", "Denim", "Felt", 
    "Flannel", "Fleece", "Gabardine", "Gingham", "Jersey", 
    "Lace", "Muslin", "Organza", "Oxford", "Pique", 
    "Poplin", "Satin", "Seersucker", "Taffeta", "Tweed", 
    "Velvet", "Voile"
]

class TextileNetModel:
    def __init__(self, model_path=None):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model = self._load_model(model_path)
        self.transform = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])

    def _load_model(self, model_path):
        # Using ResNet18 as baseline architecture
        model = models.resnet18(weights=None)
        num_ftrs = model.fc.in_features
        model.fc = nn.Linear(num_ftrs, len(FABRIC_LABELS))
        
        if model_path and os.path.exists(model_path):
            try:
                checkpoint = torch.load(model_path, map_location=self.device)
                # Handle checkpoints that contain metadata (epoch, optimizer, model state_dict)
                if 'model' in checkpoint:
                    state_dict = checkpoint['model']
                elif 'state_dict' in checkpoint:
                    state_dict = checkpoint['state_dict']
                else:
                    state_dict = checkpoint
                model.load_state_dict(state_dict, strict=False)
            except Exception as e:
                print(f"Error loading weights: {e}")
        
        model.to(self.device)
        model.eval()
        return model

    def predict(self, pil_image):
        img_t = self.transform(pil_image)
        batch_t = torch.unsqueeze(img_t, 0).to(self.device)
        
        with torch.no_grad():
            output = self.model(batch_t)
            probabilities = torch.nn.functional.softmax(output[0], dim=0)
            conf, index = torch.max(probabilities, 0)
            
        return FABRIC_LABELS[index], conf.item()

# Utility function to initialize model and handle weights
def get_textilenet_prediction(image):
    weights_path = "textilenet_resnet18.pth"
    # Note: User needs to provide this file or we use a fallback
    detector = TextileNetModel(weights_path)
    return detector.predict(image)
