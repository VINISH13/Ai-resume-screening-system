from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.cache import never_cache
from PyPDF2 import PdfReader

from .models import CustomUser, Job, JobApplication


# -------------------------
# Home Page
# -------------------------
def home(request):
    return render(request, "home.html")


# -------------------------
# Register
# -------------------------
def register_view(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        role = request.POST.get("role")

        user = CustomUser.objects.create_user(
            email=email,
            role=role,
            password=password
        )

        if role == "CANDIDATE":
            user.is_verified = True
            user.save()

        return redirect("login")

    return render(request, "register.html")


# -------------------------
# Login
# -------------------------
def login_view(request):

    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        user = authenticate(request, username=email, password=password)

        if user is None:
            return render(request, "login.html", {
                "error_message": "Invalid email or password"
            })

        if user.role == "RECRUITER" and not user.is_verified:
            return render(request, "login.html", {
                "error_message": "Your recruiter account is pending admin approval."
            })

        login(request, user)

        if user.role == "CANDIDATE":
            return redirect("candidate_dashboard")
        elif user.role == "RECRUITER":
            return redirect("recruiter_dashboard")
        elif user.role == "ADMIN":
            return redirect("/admin/")

    return render(request, "login.html")


# -------------------------
# Candidate Dashboard
# -------------------------
@login_required
@never_cache
def candidate_dashboard(request):
    if request.user.role != "CANDIDATE":
        return redirect("login")

    jobs = Job.objects.all()

    applied_jobs = JobApplication.objects.filter(
        candidate=request.user
    ).values_list("job_id", flat=True)

    context = {
        "jobs": jobs,
        "applied_jobs": applied_jobs,
        "applications_count": JobApplication.objects.filter(
            candidate=request.user
        ).count(),
    }

    return render(request, "candidate_dashboard.html", context)


# -------------------------
# Upload Resume + Safe Extract
# -------------------------
@login_required
@never_cache
def upload_resume(request):
    if request.user.role != "CANDIDATE":
        return redirect("login")

    if request.method == "POST":
        resume_file = request.FILES.get("resume")

        if resume_file:
            request.user.resume = resume_file
            request.user.save()

            file_path = request.user.resume.path

            try:
                reader = PdfReader(file_path)
                text = ""

                for page in reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        text += extracted

                if not text.strip():
                    text = "⚠ No readable text found in PDF."

                request.user.resume_text = text
                request.user.save()

            except Exception as e:
                request.user.resume_text = f"PDF Extraction Error: {str(e)}"
                request.user.save()

        return redirect("candidate_dashboard")

    return render(request, "upload_resume.html")


# -------------------------
# Candidate Applications
# -------------------------
@login_required
@never_cache
def candidate_applications(request):
    if request.user.role != "CANDIDATE":
        return redirect("login")

    applications = JobApplication.objects.filter(candidate=request.user)

    return render(request, "candidate_applications.html", {
        "applications": applications
    })


# -------------------------
# Candidate Profile
# -------------------------
@login_required
@never_cache
def candidate_profile(request):
    if request.user.role != "CANDIDATE":
        return redirect("login")

    return render(request, "candidate_profile.html")


# -------------------------
# Apply Job (Improved AI Match + Resume Required)
# -------------------------
@login_required
def apply_job(request, job_id):
    if request.user.role != "CANDIDATE":
        return redirect("login")

    # 🔥 Prevent apply without resume
    if not request.user.resume_text:
        return redirect("upload_resume")

    job = get_object_or_404(Job, id=job_id)

    resume_text = (request.user.resume_text or "").lower()

    # Remove duplicates & normalize
    job_skills = set(
        skill.strip().lower()
        for skill in job.skills.split(",")
        if skill.strip()
    )

    matched = sum(1 for skill in job_skills if skill in resume_text)
    total_skills = len(job_skills)

    match_percentage = int((matched / total_skills) * 100) if total_skills else 0

    application, created = JobApplication.objects.get_or_create(
        job=job,
        candidate=request.user
    )

    application.match_score = match_percentage
    application.save()

    return redirect("candidate_dashboard")


# -------------------------
# Recruiter Dashboard
# -------------------------
@login_required
@never_cache
def recruiter_dashboard(request):
    if request.user.role != "RECRUITER":
        return redirect("login")

    jobs = Job.objects.filter(recruiter=request.user)

    total_applicants = JobApplication.objects.filter(
        job__recruiter=request.user
    ).count()

    shortlisted = JobApplication.objects.filter(
        job__recruiter=request.user,
        status="SHORTLISTED"
    ).count()

    context = {
        "jobs": jobs,
        "active_jobs_count": jobs.count(),
        "total_applicants_count": total_applicants,
        "shortlisted_count": shortlisted,
    }

    return render(request, "recruiter_dashboard.html", context)


# -------------------------
# Post Job
# -------------------------
@login_required
@never_cache
def post_job(request):

    if request.user.role != "RECRUITER":
        return redirect("login")

    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")
        skills = request.POST.get("skills")

        if not title or not description or not skills:
            return render(request, "post_job.html", {
                "error": "All fields are required."
            })

        Job.objects.create(
            recruiter=request.user,
            title=title,
            description=description,
            skills=skills
        )

        return redirect("recruiter_dashboard")

    return render(request, "post_job.html")


# -------------------------
# Recruiter Applicants (Sorted by Highest Match)
# -------------------------
@login_required
@never_cache
def recruiter_applicants(request):
    if request.user.role != "RECRUITER":
        return redirect("login")

    applications = JobApplication.objects.filter(
        job__recruiter=request.user
    ).select_related("candidate", "job").order_by("-match_score")

    return render(request, "recruiter_applicants.html", {
        "applications": applications
    })


# -------------------------
# Shortlist Candidate
# -------------------------
@login_required
def shortlist_candidate(request, application_id):
    if request.user.role != "RECRUITER":
        return redirect("login")

    application = get_object_or_404(
        JobApplication,
        id=application_id,
        job__recruiter=request.user
    )

    application.status = "SHORTLISTED"
    application.save()

    return redirect("recruiter_applicants")


# -------------------------
# Reject Candidate
# -------------------------
@login_required
def reject_candidate(request, application_id):
    if request.user.role != "RECRUITER":
        return redirect("login")

    application = get_object_or_404(
        JobApplication,
        id=application_id,
        job__recruiter=request.user
    )

    application.status = "REJECTED"
    application.save()

    return redirect("recruiter_applicants")


# -------------------------
# Recruiter Company
# -------------------------
@login_required
@never_cache
def recruiter_company(request):
    if request.user.role != "RECRUITER":
        return redirect("login")

    return render(request, "recruiter_company.html")


# -------------------------
# Logout
# -------------------------
@login_required
def logout_view(request):
    logout(request)
    return redirect("login")