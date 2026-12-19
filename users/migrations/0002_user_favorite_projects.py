from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("users", "0001_initial"),
        ("projects", "0003_project_skills_many_to_many"),
    ]

    operations = [
        migrations.AddField(
            model_name="user",
            name="favorite_projects",
            field=models.ManyToManyField(
                blank=True,
                related_name="favorited_by",
                to="projects.project",
                verbose_name="Избранные проекты",
            ),
        ),
    ]
