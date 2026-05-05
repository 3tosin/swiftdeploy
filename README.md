# SwiftDeploy - Stage 4A

SwiftDeploy is a declarative deployment tool that generates and manages a containerized application stack from a single source of truth: manifest.yaml.

The tool builds required configurations (Nginx + Docker Compose), validates the environment, deploys the stack, and manages lifecycle operations such as promotion and teardown.

---

## 📌 Features

- Declarative infrastructure using manifest.yaml

- Automatic generation of:

 - nginx.conf

 - docker-compose.yml

- CLI tool with lifecycle commands:

 - init

 - validate

 - deploy

 - promote

 - teardown

- Canary and stable deployment modes

- Health checks and controlled rollout

- Chaos testing (canary mode only)

- Nginx reverse proxy with structured logging

---

## 📁 Project Structure

. ├── manifest.yaml ├── swiftdeploy ├── Dockerfile ├── app/ ├── templates/ ├── README.md

---

## ⚙️ Requirements

- Docker

- Docker Compose

- Python or Bash (depending on implementation)

- Nginx (validated via config test)

---

## 🚀 Getting Started

### 1. Clone the Repository

bash git clone https://github.com/3tosin/swiftdeploy.git cd swiftdeploy 

---

### 2. Make CLI Executable

bash chmod +x swiftdeploy 

---

## 📄 Manifest Configuration

All deployment configuration is defined in manifest.yaml.

Example:

yaml services:   image: swift-deploy-1-node:latest   port: 3000  nginx:   image: nginx:latest   port: 8080  network:   name: swiftdeploy-net   driver_type: bridge 

---

## 🧠 CLI Commands

### 🔹 init

Generates configuration files from templates:

bash ./swiftdeploy init 

Outputs:

- nginx.conf

- docker-compose.yml

---

### 🔹 validate

Runs pre-flight checks:

bash ./swiftdeploy validate 

Checks:

- manifest.yaml exists and is valid YAML

- Required fields are present

- Docker image exists locally

- Nginx port is not in use

- Generated nginx.conf is valid

---

### 🔹 deploy

Initializes and starts the stack:

bash ./swiftdeploy deploy 

- Runs init

- Starts containers

- Waits for /healthz (max 60 seconds)

---

### 🔹 promote

Switch between deployment modes:

bash ./swiftdeploy promote canary ./swiftdeploy promote stable 

Actions:

- Updates manifest.yaml

- Regenerates docker-compose.yml

- Restarts only the service container

- Confirms via /healthz

---

### 🔹 teardown

Stops and removes resources:

bash ./swiftdeploy teardown 

Optional cleanup:

bash ./swiftdeploy teardown --clean 

Removes:

- Containers

- Network

- Volumes

- Generated configs (with --clean)

---

## 🌐 API Endpoints

### GET /

Returns:

- Mode (stable/canary)

- Version

- Timestamp

---

### GET /healthz

Returns:

- Status

- Uptime (seconds)

---

### POST /chaos (Canary Only)

Simulate failures:

json { "mode": "slow", "duration": 5 } { "mode": "error", "rate": 0.5 } { "mode": "recover" } 

---

## 🧾 Nginx Features

- Reverse proxy to service container

- Custom error responses (502/503/504)

- Adds header: X-Deployed-By: swiftdeploy

- Forwards X-Mode

- Structured access logs:

   $time_iso8601 | $status | ${request_time}s | $upstream_addr | $request  

---

## 🐳 Docker Implementation

- Runs containers as non-root user

- Uses lightweight images (<300MB)

- Injects environment variables:

 - MODE

 - APP_VERSION

 - APP_PORT

- Uses custom bridge network

- Includes health checks (/healthz)

- Uses named volume for logs

- Service port is NOT exposed directly

---

## 🧪 Testing

To simulate grader behavior:

bash rm -f docker-compose.yml nginx.conf ./swiftdeploy init 

---

## 📸 Submission Requirements

Screenshots provided via Google Drive:

- validate output

- deploy output

- promote + /healthz confirmation

- generated configs

- nginx logs

---

## 📎 Notes

- manifest.yaml is the single source of truth

- All configs are generated dynamically

- Do not manually edit generated files

---

## Author

Oluwatosin Adeniyi
 
