---
title: ProofyX VerifyOps - HR Bot
emoji: 🛡️
colorFrom: blue
colorTo: gray
sdk: docker
app_port: 7860
---

# ProofyX VerifyOps — HR Bot

An enterprise biometric security, tamper detection, and anti-deepfake interview verification suite.  
**HR Bot** is a specialized child module of the [AI Authenticity Checker](https://github.com/ab-rar-6024/ai-authenticity-checker) ecosystem ([ProofyX Web App](https://proofyx.vercel.app/)).

**Live App**: [https://abr-6024-proofyx-hr-bot.hf.space](https://abr-6024-proofyx-hr-bot.hf.space)  
**Hugging Face Space**: [abr-6024/proofyx-hr-bot](https://huggingface.co/spaces/abr-6024/proofyx-hr-bot)

## Project Creators
- **Muhammed Sayeedur Rahman** — CEO
- **Mohamed Abrar** — Creator & Developer
- **Mohamed Shahid** — Creator & Developer

## Key Features
- **Live Proctored Interview Room (`/meet/{id}`)**: WebRTC video/audio, enforced Entire-Screen sharing, fullscreen lockout on tab/window switch, live eye tracking, voice activity, and anti-deepfake face ML checks.
- **HR Operations Dashboard (`/hr` & `/history`)**: Schedule interviews, dispatch email invites, monitor live/upcoming sessions, and archive completed/cancelled calls.
- **New HR Registration & Admin Approval (`/login`)**: New HRs can register with company proof documents; admins receive an email with the attached proof and Accept/Reject review page.
- **ML Deepfake Gate (`/verify`) & Review Queue (`/review`)**: Multi-modal ONNX deepfake/tamper detection with Grad-CAM heatmaps and Ed25519 cryptographic certificates.

## Local Development
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

## Deploying to Hugging Face Spaces (Docker)
1. Create a new Space on [huggingface.co/new-space](https://huggingface.co/new-space) and select **Docker** as the SDK.
2. Push this repository to your Space (or connect it).
3. In **Space Settings → Variables and secrets**, add:
   - `VERIFYOPS_PUBLIC_URL` = `https://<your-username>-<your-space>.hf.space`
   - `ADMIN_EMAIL` = your admin email address
   - `VERIFYOPS_SMTP_HOST`, `VERIFYOPS_SMTP_PORT`, `VERIFYOPS_SMTP_USER`, `VERIFYOPS_SMTP_PASS`, `VERIFYOPS_SMTP_FROM`
