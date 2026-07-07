# 🎤 SpeakCampus

> A role-based web platform for managing college speech and oratory contests — connecting College Admins, Tutors, and Students in one unified portal.

### 🚀 **Live Demo:** [https://speakcampus.onrender.com/](https://speakcampus.onrender.com/)

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Data Models](#-data-models)
- [User Roles & Permissions](#-user-roles--permissions)
- [URL Routes](#-url-routes)
- [Installation & Setup](#-installation--setup)
- [Running the Project](#-running-the-project)
- [Environment Configuration](#-environment-configuration)
- [Database](#-database)
- [Static & Media Files](#-static--media-files)
- [Admin Panel](#-admin-panel)
- [Contributing](#-contributing)

---

## 🌐 Overview

**SpeakCampus** is a full-stack Django web application designed for colleges to host and manage various speech and oratory contests. The platform supports three distinct user roles — **College Admins**, **Tutors**, and **Students** — each with their own tailored dashboard, permissions, and workflow.

Key capabilities include:
- Colleges posting and managing contests with tutor assignment
- Tutors applying to colleges, creating contests, and grading student submissions
- Students participating in contests, submitting entries (text/audio/video), and viewing leaderboards
- Announcement system for college-wide communication
- Score breakdown using a structured rubric (Clarity, Content, Confidence, Engagement)
- CSV export of contest scores for college admins

---

## ✨ Features

### 🏛️ College Admin
- Register a college and get a unique **college code** for student enrollment
- View and manage all enrolled students (activate/deactivate)
- Review, approve, or reject **tutor applications**
- Create and manage contests, assign tutors to grade them
- Approve or reject **contest requests** submitted by tutors
- View all submission scores and export them as **CSV**
- Post college-wide announcements

### 🧑‍🏫 Tutor
- Register and apply to multiple colleges for teaching authorization
- Create contests (pending college admin approval) or propose contest requests
- Toggle contest status (open/closed)
- View and **grade student submissions** using a structured rubric
- Track grading history and student performance stats
- Post announcements to students

### 🎓 Student
- Register under a specific college using a unique college code
- Browse and participate in open contests
- Submit entries with text, audio, and/or video files
- View **contest-level and global leaderboards**
- Track personal submission history and scores
- View announcements from college admins and tutors

### 🔐 Authentication
- Custom user model extending `AbstractUser` with role-based access
- Separate registration flows for each role
- Login redirects to the appropriate role dashboard
- Unified profile page with role-specific detail sections

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.x, Django 4.x |
| **Database** | SQLite3 (development) |
| **Frontend** | Django Templates (HTML/CSS/JS) |
| **Authentication** | Django built-in auth + custom `AbstractUser` |
| **File Uploads** | Django `FileField` / `ImageField` + Pillow |
| **Static Files** | Django `staticfiles` |
| **Time Zone** | Asia/Kolkata (IST) |

---

## 📁 Project Structure

```
Django Project/
│
├── manage.py                    # Django management entry point
├── db.sqlite3                   # SQLite database file
│
├── speakcampus/                 # Main project configuration
│   ├── settings.py              # Project settings
│   ├── urls.py                  # Root URL configuration
│   ├── wsgi.py                  # WSGI application entry
│   └── asgi.py                  # ASGI application entry
│
├── accounts/                    # Authentication & user management
│   ├── models.py                # CustomUser model
│   ├── views.py                 # Login, register, profile views
│   ├── forms.py                 # Registration & profile forms
│   ├── urls.py                  # Auth URL routes
│   └── admin.py                 # Admin registration
│
├── college/                     # College admin functionality
│   ├── models.py                # College, CollegeProfile models
│   ├── views.py                 # Dashboard, tutor mgmt, student mgmt
│   ├── urls.py                  # College URL routes
│   └── admin.py
│
├── tutor/                       # Tutor functionality
│   ├── models.py                # TutorApplication, TutorProfile models
│   ├── views.py                 # Dashboard, contest & grading views
│   ├── urls.py                  # Tutor URL routes
│   └── admin.py
│
├── student/                     # Student functionality
│   ├── models.py                # StudentProfile model
│   ├── views.py                 # Dashboard, contest, leaderboard views
│   ├── urls.py                  # Student URL routes
│   └── admin.py
│
├── contests/                    # Contest & submission system
│   ├── models.py                # Contest, Submission, Score, ContestRequest
│   ├── views.py                 # Contest browsing/detail views
│   ├── urls.py                  # Contest URL routes
│   └── admin.py
│
├── core/                        # Shared/general functionality
│   ├── models.py                # Announcement model
│   ├── views.py                 # Homepage view
│   └── urls.py                  # Core URL routes
│
├── templates/                   # HTML templates
│   ├── base.html                # Site-wide base template
│   ├── accounts/                # Login, register, profile templates
│   ├── college/                 # College admin templates
│   ├── tutor/                   # Tutor templates
│   ├── student/                 # Student templates
│   ├── contests/                # Contest templates
│   └── core/                   # Homepage, shared templates
│
├── static/                      # Static assets
│   ├── css/                     # Stylesheets
│   └── js/                      # JavaScript files
│
└── media/                       # Uploaded files (runtime)
    ├── profile_pics/            # User profile images
    └── submissions/             # Contest submission files
        ├── audio/
        └── video/
```

---

## 🗄️ Data Models

### `accounts` App

#### `CustomUser` (extends `AbstractUser`)
| Field | Type | Description |
|-------|------|-------------|
| `role` | CharField | `college_admin`, `tutor`, or `student` |
| `profile_picture` | ImageField | Optional profile photo |
| `phone` | CharField | Contact number |
| `bio` | TextField | Short user bio |
| `created_at` | DateTimeField | Account creation timestamp |

---

### `college` App

#### `College`
| Field | Type | Description |
|-------|------|-------------|
| `name` | CharField | College full name |
| `code` | CharField | Auto-generated unique 8-char code |
| `address` | TextField | College address |
| `is_active` | BooleanField | Active/inactive status |

#### `CollegeProfile`
| Field | Type | Description |
|-------|------|-------------|
| `user` | OneToOneField → `CustomUser` | Linked admin user |
| `college` | OneToOneField → `College` | Linked college entity |
| `institution_name` | CharField | Display name for the institution |
| `designation` | CharField | Admin's role title |

---

### `tutor` App

#### `TutorApplication`
| Field | Type | Description |
|-------|------|-------------|
| `user` | ForeignKey → `CustomUser` | Applying tutor |
| `college` | ForeignKey → `College` | Target college (null = base profile) |
| `expertise` | CharField | Subject/domain expertise |
| `qualification` | CharField | Educational qualification |
| `experience_years` | PositiveIntegerField | Years of experience |
| `status` | CharField | `pending`, `approved`, `rejected` |
| `reviewed_by` | ForeignKey → `CustomUser` | College admin who reviewed |
| `rejection_reason` | TextField | Reason if rejected |

#### `TutorProfile`
| Field | Type | Description |
|-------|------|-------------|
| `user` | OneToOneField → `CustomUser` | Linked tutor user |
| `college` | ForeignKey → `College` | Associated college |
| `total_contests` | PositiveIntegerField | Contests conducted |
| `total_students` | PositiveIntegerField | Students evaluated |
| `rating` | DecimalField | Tutor rating |

---

### `student` App

#### `StudentProfile`
| Field | Type | Description |
|-------|------|-------------|
| `user` | OneToOneField → `CustomUser` | Linked student user |
| `college` | ForeignKey → `College` | Enrolled college |
| `total_score` | PositiveIntegerField | Cumulative score |
| `rank` | PositiveIntegerField | Global leaderboard rank |
| `contests_participated` | PositiveIntegerField | Total contests joined |
| `contests_won` | PositiveIntegerField | Contests won |
| `institution` | CharField | Institution name (text) |
| `year_of_study` | CharField | Current year of study |

---

### `contests` App

#### `Contest`
| Field | Type | Description |
|-------|------|-------------|
| `title` | CharField | Contest name |
| `description` | TextField | Details about the contest |
| `category` | CharField | `speech`, `extempore`, `storytelling`, `presentation`, `poetry` |
| `college` | ForeignKey → `College` | Hosting college |
| `created_by` | ForeignKey → `CustomUser` | Creator (admin or tutor) |
| `assigned_tutor` | ForeignKey → `CustomUser` | Evaluator assigned by admin |
| `status` | CharField | `draft`, `open`, `closed`, `completed` |
| `deadline` | DateTimeField | Submission deadline |
| `max_participants` | PositiveIntegerField | Capacity limit |
| `prize_description` | CharField | Prize details |
| `rules` | TextField | Contest rules |

#### `Submission`
| Field | Type | Description |
|-------|------|-------------|
| `student` | ForeignKey → `CustomUser` | Submitting student |
| `contest` | ForeignKey → `Contest` | Associated contest |
| `title` | CharField | Entry title |
| `content` | TextField | Speech/presentation text |
| `audio_file` | FileField | Optional audio upload |
| `video_file` | FileField | Optional video upload |
| `score` | PositiveIntegerField | Total score (auto-set from `Score`) |
| `rank` | PositiveIntegerField | Leaderboard rank |
| `is_graded` | BooleanField | Whether graded by tutor |

#### `Score`
| Field | Type | Description |
|-------|------|-------------|
| `submission` | OneToOneField → `Submission` | Linked submission |
| `clarity` | PositiveIntegerField | Score out of 25 |
| `content_quality` | PositiveIntegerField | Score out of 25 |
| `confidence` | PositiveIntegerField | Score out of 25 |
| `engagement` | PositiveIntegerField | Score out of 25 |
| `total` | PositiveIntegerField | Auto-calculated sum (max 100) |
| `graded_by` | ForeignKey → `CustomUser` | Grading tutor |

#### `ContestRequest`
| Field | Type | Description |
|-------|------|-------------|
| `tutor` | ForeignKey → `CustomUser` | Requesting tutor |
| `college` | ForeignKey → `College` | Target college |
| `title` | CharField | Proposed contest title |
| `category` | CharField | Contest type |
| `proposed_deadline` | DateTimeField | Suggested deadline |
| `status` | CharField | `pending`, `approved`, `rejected` |

---

### `core` App

#### `Announcement`
| Field | Type | Description |
|-------|------|-------------|
| `posted_by` | ForeignKey → `CustomUser` | Author (admin or tutor) |
| `title` | CharField | Announcement headline |
| `body` | TextField | Full announcement text |
| `created_at` | DateTimeField | Post timestamp |

---

## 👥 User Roles & Permissions

| Feature | Student | Tutor | College Admin |
|---------|:-------:|:-----:|:-------------:|
| View contests | ✅ | ✅ | ✅ |
| Submit entries | ✅ | ❌ | ❌ |
| View leaderboard | ✅ | ✅ | ✅ |
| Grade submissions | ❌ | ✅ | ❌ |
| Create contests | ❌ | ✅ | ✅ |
| Request contest (to college) | ❌ | ✅ | ❌ |
| Approve/reject tutors | ❌ | ❌ | ✅ |
| Manage students | ❌ | ❌ | ✅ |
| Export CSV scores | ❌ | ❌ | ✅ |
| Post announcements | ❌ | ✅ | ✅ |

---

## 🗺️ URL Routes

### Root
| URL | App | Description |
|-----|-----|-------------|
| `/` | core | Homepage / landing |
| `/admin/` | Django Admin | Admin panel |

### Accounts (`/accounts/`)
| URL | View | Description |
|-----|------|-------------|
| `login/` | `login_view` | User login |
| `logout/` | `logout_view` | User logout |
| `register/student/` | `register_student` | Student registration |
| `register/tutor/` | `register_tutor` | Tutor registration |
| `register/college/` | `register_college` | College admin registration |
| `profile/` | `profile_view` | View & update profile |

### College Admin (`/college/`)
| URL | View | Description |
|-----|------|-------------|
| `dashboard/` | `dashboard` | College admin dashboard |
| `tutors/` | `tutor_applications` | List all tutor applications |
| `tutors/<pk>/` | `tutor_detail` | Tutor application detail |
| `tutors/<pk>/approve/` | `approve_tutor` | Approve a tutor |
| `tutors/<pk>/reject/` | `reject_tutor` | Reject a tutor |
| `tutors/<pk>/remove/` | `remove_tutor` | Remove approved tutor |
| `students/` | `all_students` | List all students |
| `students/<pk>/` | `student_detail` | Student detail view |
| `students/<pk>/toggle/` | `toggle_student_status` | Activate/deactivate student |
| `contests/` | `all_contests` | All contests for college |
| `contests/create/` | `create_contest_admin` | Create a new contest |
| `contests/<pk>/` | `contest_detail` | Contest detail |
| `contests/<pk>/approve/` | `approve_contest_request` | Approve tutor's contest request |
| `contests/<pk>/reject/` | `reject_contest_request` | Reject tutor's contest request |
| `announcements/` | `post_announcement` | Post an announcement |
| `export/scores/` | `export_scores_csv` | Download scores as CSV |

### Tutor (`/tutor/`)
| URL | View | Description |
|-----|------|-------------|
| `dashboard/` | `dashboard` | Tutor dashboard |
| `qualifications/` | `update_qualifications` | Update expertise/qualification |
| `contests/` | `my_contests` | Assigned/created contests |
| `contests/create/` | `create_contest` | Create or request a contest |
| `contests/<pk>/edit/` | `edit_contest` | Edit contest details |
| `contests/<pk>/toggle/` | `toggle_contest_status` | Open/close a contest |
| `contests/<pk>/submissions/` | `contest_submissions` | View all submissions |
| `submissions/<pk>/grade/` | `grade_submission` | Grade a student submission |
| `announcements/` | `post_announcement` | Post announcement |
| `colleges/` | `college_list` | Browse colleges to apply |
| `colleges/<id>/apply/` | `apply_to_college` | Apply to a college |

### Student (`/student/`)
| URL | View | Description |
|-----|------|-------------|
| `dashboard/` | `dashboard` | Student dashboard |
| `contests/` | `contest_list` | Browse available contests |
| `contests/<pk>/` | `contest_detail` | Contest details |
| `contests/<pk>/submit/` | `submit_entry` | Submit a contest entry |
| `leaderboard/<pk>/` | `leaderboard` | Contest leaderboard |
| `leaderboard/` | `global_leaderboard` | Platform-wide leaderboard |
| `my-submissions/` | `my_submissions` | Personal submission history |
| `announcements/` | `all_announcements` | Read announcements |

---

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git (optional)

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd "Django Project"
```

### 2. Create a Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install django pillow
```

> **Note:** `Pillow` is required for `ImageField` support on the `CustomUser` profile picture.

### 4. Apply Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a Superuser (for Django Admin)

```bash
python manage.py createsuperuser
```

### 6. Collect Static Files (Optional for development)

```bash
python manage.py collectstatic
```

---

## 🚀 Running the Project

```bash
python manage.py runserver
```

The development server will start at **http://127.0.0.1:8000/**.

| Page | URL |
|------|-----|
| Homepage | http://127.0.0.1:8000/ |
| Login | http://127.0.0.1:8000/accounts/login/ |
| Student Register | http://127.0.0.1:8000/accounts/register/student/ |
| Tutor Register | http://127.0.0.1:8000/accounts/register/tutor/ |
| College Register | http://127.0.0.1:8000/accounts/register/college/ |
| Django Admin | http://127.0.0.1:8000/admin/ |

---

## 🔧 Environment Configuration

The current `settings.py` is configured for **development**. For production, you must:

1. **Change the `SECRET_KEY`** — never use the default insecure key in production.
2. **Set `DEBUG = False`** and configure `ALLOWED_HOSTS` properly.
3. **Switch to a production database** (e.g., PostgreSQL).
4. **Configure email backend** for password resets and notifications.

Example production settings:

```python
# settings.py (production overrides)
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST', 'localhost'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
```

Use a `.env` file with a package like `python-decouple` or `django-environ` to manage secrets.

---

## 🗃️ Database

The project uses **SQLite3** by default, suitable for development and small deployments.

- Database file: `db.sqlite3` (auto-created on first migration)
- Custom User Model: `accounts.CustomUser` (configured via `AUTH_USER_MODEL`)
- Time zone: `Asia/Kolkata` (IST)

---

## 📦 Static & Media Files

### Static Files
- Located in `/static/css/` and `/static/js/`
- Served automatically in development via `DEBUG = True`
- Use `python manage.py collectstatic` to aggregate for production

### Media Files
- Uploaded at runtime to `/media/`
- Subfolders:
  - `profile_pics/` — user profile pictures
  - `submissions/audio/` — audio contest entries
  - `submissions/video/` — video contest entries
- Served by Django in development (via `MEDIA_URL` + `MEDIA_ROOT` settings)

---

## 🛡️ Admin Panel

Access the Django admin at `/admin/` using a superuser account.

From the admin panel you can:
- Manage all users, roles, and permissions
- View and edit contest, submission, and score records
- Inspect all college and tutor application data
- Debug data directly without using the front-end UI

---

## 📊 Scoring Rubric

Each submission is evaluated by a tutor using four criteria, each scored out of **25 points**:

| Criterion | Max Score |
|-----------|----------:|
| Clarity | 25 |
| Content Quality | 25 |
| Confidence | 25 |
| Engagement | 25 |
| **Total** | **100** |

The `Score.save()` method auto-calculates the total and syncs it back to the `Submission` record, marking it as graded.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes and commit: `git commit -m "Add my feature"`
4. Push to your fork: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

This project is developed as an academic assignment. All rights reserved.

---

<div align="center">
  <strong>Built with ❤️ using Django</strong><br/>
  <em>SpeakCampus — Empowering Student Voice</em>
</div>
