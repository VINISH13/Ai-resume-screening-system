from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('recruiter/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('candidate/', views.candidate_dashboard, name='candidate_dashboard'),
    path('recruiter/', views.recruiter_dashboard, name='recruiter_dashboard'),
    path('post-job/', views.post_job, name='post_job'),
    path("recruiter/applicants/", views.recruiter_applicants, name="recruiter_applicants"),
    path("recruiter/company/", views.recruiter_company, name="recruiter_company"),
    path("candidate/upload-resume/", views.upload_resume, name="upload_resume"),
    path("candidate/applications/", views.candidate_applications, name="candidate_applications"),
    path("candidate/profile/", views.candidate_profile, name="candidate_profile"),
    path("apply-job/<int:job_id>/", views.apply_job, name="apply_job"),
    path("shortlist/<int:application_id>/", views.shortlist_candidate, name="shortlist_candidate"),
    path("reject/<int:application_id>/", views.reject_candidate, name="reject_candidate"),
]