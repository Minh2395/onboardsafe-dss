# 📊 Decision Support System (DSS)

Khung dự án nền cho hệ hỗ trợ ra quyết định: một backend dùng chung cho Web và Mobile.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)
![ECharts](https://img.shields.io/badge/ECharts-AA344D?style=for-the-badge&logo=apacheecharts&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)
![Dart](https://img.shields.io/badge/Dart-0175C2?style=for-the-badge&logo=dart&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

## 📑 Mục lục

- [Tính năng](#-tính-năng)
- [Kiến trúc](#-kiến-trúc)
- [Cài đặt](#-cài-đặt)
- [API](#-api)
- [Xử lý lỗi](#-xử-lý-lỗi-thường-gặp)
- [Làm việc nhóm](#-làm-việc-nhóm)

## ✨ Tính năng

| Tính năng                             |  Web   |   Mobile    |
| ------------------------------------- | :----: | :---------: |
| 🔐 Đăng nhập JWT                      |   ✅   |     ✅      |
| 📋 Danh sách và chi tiết case         |   ✅   |     ✅      |
| 📝 Ra quyết định kèm lý do, phê duyệt |   ✅   |     ⏳      |
| ▶️ Replay                             | ✅ SSE | 🧪 Mô phỏng |
| 🧾 Ghi Audit Log (backend)            |   ✅   |             |

**Phân quyền (RBAC)**

- `analyst`: xem case và ra quyết định.
- `admin`: như analyst, thêm quyền phê duyệt. Không được tự duyệt quyết định của mình.

**Vòng đời case:** `OPEN` → `PENDING_APPROVAL` → `APPROVED`

## 🏗 Kiến trúc

```mermaid
flowchart LR
  W[React Web] -->|REST / SSE| A[FastAPI]
  M[Flutter App] -->|REST| A
  A --> D[(PostgreSQL)]
```

```
dss-base/
├── backend/app/     # API, models, bảo mật
├── web/src/         # React + Vite
├── mobile/lib/      # Flutter
├── docker-compose.yml
└── .env.example
```

## 🚀 Cài đặt

### 1. Yêu cầu

| Công cụ                                       | Docker | Local |
| --------------------------------------------- | :----: | :---: |
| Git                                           |   ✅   |  ✅   |
| Docker Desktop                                |   ✅   |       |
| Python 3.12 trở lên                           |        |  ✅   |
| Node.js LTS                                   |        |  ✅   |
| PostgreSQL                                    |        |  ✅   |
| Flutter SDK + Android Studio (chỉ cho mobile) |   ✅   |  ✅   |

### 2. Cấu hình

```powershell
git clone <URL_REPO>
cd <TEN_REPO>
cp .env.example .env
```

Sửa file `.env`:

| Biến                | Ý nghĩa                              |
| ------------------- | ------------------------------------ |
| `POSTGRES_PASSWORD` | Mật khẩu database Docker (chữ và số) |
| `DATABASE_URL`      | Kết nối database local               |
| `JWT_SECRET`        | Chuỗi ngẫu nhiên, ít nhất 32 ký tự   |
| `SEED_PASSWORD`     | Mật khẩu của 2 tài khoản demo        |

> ⚠️ Không commit file `.env`.

### 3A. 🐳 Chạy bằng Docker

```powershell
docker compose up -d --build
docker compose logs -f
docker compose stop
```

### 3B. 💻 Chạy local

Tạo database một lần trong pgAdmin, chạy **từng lệnh**:

```sql
CREATE USER dss WITH PASSWORD 'your_password';
```

```sql
CREATE DATABASE dss OWNER dss;
```

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --reload --host 0.0.0.0
```

Web (terminal thứ hai):

```powershell
cd web
npm install
npm run dev
```

### 4. 📱 Mobile

```powershell
cd mobile
flutter pub get
flutter run
```

Điện thoại thật (cùng Wi-Fi với máy tính):

```powershell
flutter run --dart-define=API_URL=http://<IP_MAY_TINH>:8000/api/v1
```

### 5. Truy cập

| Dịch vụ  | Địa chỉ                    |
| -------- | -------------------------- |
| Web      | http://localhost:5173      |
| API docs | http://localhost:8000/docs |

Tài khoản demo: `admin@example.com`, `analyst@example.com` (mật khẩu là `SEED_PASSWORD`).

## 🔌 API

Tiền tố: `/api/v1`

| Method    | Đường dẫn                  | Chức năng               |
| --------- | -------------------------- | ----------------------- |
| POST      | `/auth/login`              | Đăng nhập               |
| GET       | `/auth/me`                 | Thông tin người dùng    |
| GET       | `/cases`                   | Danh sách case          |
| GET       | `/cases/{id}`              | Chi tiết case           |
| POST      | `/cases/{id}/decisions`    | Ra quyết định           |
| POST      | `/cases/{id}/approve`      | Phê duyệt (admin)       |
| GET, POST | `/simulations`             | Xem, tạo phiên mô phỏng |
| GET       | `/simulations/{id}/stream` | Replay (SSE)            |

## 🛠 Xử lý lỗi thường gặp

| Lỗi                                            | Cách xử lý                                                                                |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Web chạy ở cổng 5174, không đăng nhập được     | Tắt bản web đang chiếm cổng 5173: `docker compose stop web`                               |
| `Could not parse SQLAlchemy URL`               | Kiểm tra định dạng `DATABASE_URL`                                                         |
| Đổi `SEED_PASSWORD` nhưng vẫn dùng mật khẩu cũ | Tài khoản chỉ tạo lần đầu. Xóa dữ liệu rồi chạy lại (`docker compose down -v` với Docker) |
| Mobile không kết nối được                      | Máy ảo Android dùng `10.0.2.2`, điện thoại thật dùng IP máy tính                          |

> ⚠️ `docker compose down -v` xóa toàn bộ dữ liệu database Docker.

## 🤝 Làm việc nhóm

```powershell
git switch main
git pull
git switch -c feature/ten-chuc-nang
git add .
git commit -m "feat: mo ta ngan"
git push -u origin feature/ten-chuc-nang
```

Sau đó mở Pull Request để thành viên khác xem trước khi gộp vào `main`.

## 🗺 Việc cần làm tiếp

- [ ] Alembic migration
- [ ] Unit test
- [ ] Refresh token và giới hạn số lần đăng nhập
- [ ] Màn hình Audit Log
- [ ] Form ra quyết định và replay thật trên mobile
