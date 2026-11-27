"""
Test factories for HireTrack models — shared across all test modules.
Uses factory-boy for clean, composable test data.
"""

import factory
from django.contrib.auth import get_user_model

from hiretrack.applications.models import Application, InterviewRound
from hiretrack.companies.models import Company

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    username = factory.Sequence(lambda n: f"user_{n}")
    email = factory.LazyAttribute(lambda obj: f"{obj.username}@example.com")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    password = factory.PostGenerationMethodCall("set_password", "TestP@ss123!")
    target_role = "Software Engineer"
    is_open_to_work = True


class CompanyFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Company

    owner = factory.SubFactory(UserFactory)
    name = factory.Faker("company")
    website = factory.Faker("url")
    industry = factory.Iterator(["Technology", "Finance", "Healthcare", "E-commerce", "Education"])
    size = factory.Iterator(Company.CompanySize.values)
    location = factory.Faker("city")


class ApplicationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Application

    owner = factory.SubFactory(UserFactory)
    company = factory.SubFactory(CompanyFactory, owner=factory.SelfAttribute("..owner"))
    job_title = factory.Iterator([
        "Backend Engineer", "Full-Stack Developer", "DevOps Engineer",
        "ML Engineer", "Security Analyst", "Software Architect",
    ])
    job_type = Application.JobType.FULL_TIME
    work_mode = Application.WorkMode.REMOTE
    status = Application.Status.APPLIED
    applied_date = factory.Faker("date_this_month")
    location = factory.Faker("city")
    salary_min = factory.Faker("random_int", min=60000, max=100000, step=5000)
    salary_max = factory.LazyAttribute(lambda obj: obj.salary_min + 30000)
    tags = "python,django,remote"
    source = factory.Iterator(["LinkedIn", "Company Site", "Referral", "Indeed", "AngelList"])
    excitement_level = factory.Faker("random_int", min=1, max=5)


class InterviewRoundFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = InterviewRound

    application = factory.SubFactory(ApplicationFactory)
    round_type = InterviewRound.RoundType.TECHNICAL
    round_number = factory.Sequence(lambda n: n + 1)
    outcome = InterviewRound.Outcome.PENDING
    interviewer = factory.Faker("name")
    duration_min = 60
