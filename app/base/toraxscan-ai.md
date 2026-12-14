# ToraxScan AI

## Quick facts

- **What it is:** a full-stack platform that classifies diseases in chest X-ray images (radiografias de tórax) with a neural network, to support clinical triage.
- **Author:** André Paiva Garcia — personal project, developed solo.
- **Started:** March 2026.
- **Type:** three services: web frontend, backend API and an AI microservice.
- **Main technologies:** React + Vite + TypeScript (frontend), NestJS (backend), Flask + PyTorch (AI microservice), PostgreSQL 15, TypeORM, Swagger, Flasgger, Docker and Docker Compose.
- **Classes predicted:** Covid, Lung Opacity, Normal and Viral Pneumonia.
- **Repository:** https://github.com/andregarcia0412/ToraxScanAI

## Summary

The user uploads a chest X-ray image in the browser and receives the predicted condition together with a confidence percentage, a description of the condition and recommendations. The prediction is made by a **convolutional neural network built and trained from scratch in PyTorch** (no pretrained model).

The system is split into three services along a language boundary: a TypeScript web layer (React frontend and NestJS backend) and a Python machine-learning layer (Flask + PyTorch). It is a learning and portfolio project, not a clinical tool: the result is the model's estimate, not a diagnosis.

## How it works

### Architecture

```
Browser → Frontend React (port 5173) → Backend NestJS (port 3000) → AI microservice Flask (port 8000) → PyTorch model (.pth)
```

1. **Frontend — React + Vite:** drag-and-drop upload area and a result card with the diagnosis.
2. **Backend — NestJS:** receives the image, forwards it to the AI microservice, handles its errors and returns the result. It also provides health checks and Swagger documentation at `/docs`.
3. **AI microservice — Flask + PyTorch:** the only part that runs the model. It loads the network once at startup and exposes `POST /predict` and `GET /health`, documented with Flasgger at `/apidocs/`.

### Prediction flow

1. The user uploads an X-ray (JPEG, PNG or JPG, up to 10 MB) and clicks to start the analysis.
2. The frontend sends the image to the backend (`POST /classification/analyze`, multipart form with the field `image`).
3. The backend rebuilds the multipart request and forwards the image to the microservice (`POST /predict`) over the internal Docker network.
4. The microservice preprocesses the image (converts to RGB, resizes to 224 × 224 and normalises it), runs the network, applies softmax and returns the most likely class and its confidence.
5. The backend returns `{ class_name, confidence }` to the frontend.
6. The frontend shows the condition, the confidence percentage and the associated recommendations.

### The neural network

`ToraxRadiographyModel` is a custom CNN:

- **7 convolutional blocks**, each with Conv2d → BatchNorm → LeakyReLU, with max pooling in the earlier blocks. The number of channels doubles at each block, from 32 up to 2048.
- **Global average pooling** at the end, so the classifier receives a 2048-value vector regardless of the image size.
- **Classifier head:** Dropout (0.5) → Linear (2048 → 512) → BatchNorm → LeakyReLU → Dropout (0.25) → Linear (512 → 4). Strong dropout reduces overfitting, which is important when training from scratch on medical data.

### Training

- The dataset is organised in one folder per class and loaded with torchvision's `ImageFolder`.
- 80/20 random split into training and test sets, using two dataset objects over the same folder so the training part gets data augmentation and the test part does not.
- Augmentation: random horizontal flip, random rotation of up to 10°, and brightness and contrast jitter.
- Cross-entropy loss, Adam optimiser (learning rate 0.001), batch size 32, up to 100 epochs, reporting loss and accuracy every epoch.
- Weights are saved even if training is stopped with Ctrl+C, so a good model is never lost.
- Inference uses exactly the same preprocessing as training, without the random augmentation.

### Backend details

- The upload is received with NestJS's file interceptor (Multer). If no file is sent, it returns `400`.
- Errors from the microservice are translated into proper HTTP errors (for example, an invalid image becomes a `400` for the client).
- `GET /system/health` reports the backend's CPU, memory and uptime; `GET /system/health/microservice` checks whether the AI service is alive.
- The backend also includes a user and authentication module (JWT access and refresh tokens, bcrypt, PostgreSQL with TypeORM) built with a ports-and-adapters layout and one use case per class, prepared for future features such as user accounts and analysis history.

### Frontend details

- The model only returns a class name and a number; the frontend maps each class to a display name, a description and a list of recommendations.
- The "Lung_Opacity" class is presented to the user as **"Outras Condições" (Other Conditions)**, with careful wording that recommends seeing a specialist.
- The confidence is shown as a percentage and grouped into levels (very high, high, moderate, low) to drive the visual style.
- Errors are shown with a toast message.

### Development environment

Docker Compose runs four containers — frontend, backend, AI microservice and PostgreSQL — with hot reload in all three application services (source code mounted into the containers). Services talk to each other through Docker service names, while the browser uses `localhost`.

## Running locally

Requires Docker and Docker Compose. Create the three `.env` files (`backend`, `frontend`, `ai_microservice`) from the examples, then run `docker compose build` and `docker compose up`. Frontend: `http://localhost:5173`; backend: `http://localhost:3000` (Swagger at `/docs`); AI microservice: `http://localhost:8000` (Flasgger at `/apidocs/`).

## Skills demonstrated

Designing and training a CNN from scratch in PyTorch, image preprocessing and data augmentation, serving a model with Flask, microservice architecture, forwarding file uploads between services, NestJS backend development, React frontend, API documentation (Swagger and Flasgger), and Docker Compose development environments.

## Links

- Repository: https://github.com/andregarcia0412/ToraxScanAI
