# Thai National ID Card Reader Agent

A simple local desktop agent for reading Thai National ID cards via a smart card reader.

## Prerequisites

- **Python 3.11+**
- **Smart card reader** (USB) with appropriate drivers installed
- **Windows Smart Card service** must be running

## Setup

```bash
pip install -r requirements.txt
```

> **Note:** On Windows, `pyscard` may require [Microsoft Visual C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) to compile. If installation fails, try installing a pre-built wheel:
>
> ```bash
> pip install pyscard --only-binary=:all:
> ```

## Run

```bash
uvicorn app:app --host 127.0.0.1 --port 8181
```

Or run directly:

```bash
python app.py
```

The server starts at **http://127.0.0.1:8181**.

## API Endpoints

### GET /health

Check if the service and card reader are available.

**Response:**

```json
{
  "status": "ok",
  "readerConnected": true
}
```

### GET /read-card

Read data from the inserted Thai National ID card.

**Success Response:**

```json
{
  "success": true,
  "data": {
    "citizenId": "1234567890123",
    "fullNameTh": "นาย ทดสอบ ตัวอย่าง",
    "fullNameEn": "Mr. Test Example",
    "birthDate": "01/01/1990",
    "gender": "ชาย",
    "address": "123 ถนนตัวอย่าง แขวงตัวอย่าง เขตตัวอย่าง กรุงเทพมหานคร",
    "photoBase64": "/9j/4AAQSkZJRg..."
  }
}
```

**Error Response:**

```json
{
  "success": false,
  "message": "Card not found"
}
```

## Build Standalone EXE

### 1. Install PyInstaller

```bash
pip install pyinstaller
```

### 2. Build

To build the executable with the custom name (`card-reader`). Note: this build no longer uses a custom icon.

```bash
# Build standalone EXE (no icon)
pyinstaller --onefile --hidden-import=smartcard --hidden-import=pythaiidcard --name "card-reader" app.py
```

The executable will be created at `dist/card-reader.exe`.

### 3. Run

Double-click `dist/card-reader.exe` or run from command line:

```bash
dist\card-reader.exe
```

The server will start on **http://127.0.0.1:8181**.

### 4. Deploying to Other Machines

To deploy the agent to another computer, you only need to copy the single **`dist/card-reader.exe`** file. You **do not** need to install Python or any dependencies on the target machine.

However, the target machine must meet the following requirements:
1. **Smart Card Reader:** Connected via USB with correct drivers installed.
2. **Windows Smart Card Service:** Must be running.
   * To check: Press `Win + R`, type `services.msc`, locate the **Smart Card** service, and ensure its Status is **Running** (and Startup type is set to **Automatic**).

### Troubleshooting PyInstaller Build

If the built `.exe` fails to find `pyscard` or `pythaiidcard`, use hidden imports:

```bash
pyinstaller --onefile --hidden-import=smartcard --hidden-import=pythaiidcard app.py
```

If the console window closes immediately on error, run from command prompt to see the output:

```bash
cd dist
card-reader.exe
```
