from django.db import migrations, models


def copy_legacy_skill_links(apps, schema_editor):
    project_model = apps.get_model("projects", "Project")
    database = schema_editor.connection.alias
    projects = project_model.objects.using(database).exclude(
        skills_id__isnull=True
    )
    for project in projects.iterator():
        project.skills_new.add(project.skills_id)


class Migration(migrations.Migration):
    dependencies = [("projects", "0002_initial")]

    operations = [
        migrations.AddField(
            model_name="project",
            name="skills_new",
            field=models.ManyToManyField(
                blank=True,
                related_name="+",
                to="projects.skill",
                verbose_name="Навыки, необходимые проекту",
            ),
        ),
        migrations.RunPython(
            copy_legacy_skill_links,
            migrations.RunPython.noop,
        ),
        migrations.RemoveField(
            model_name="project",
            name="skills",
        ),
        migrations.RenameField(
            model_name="project",
            old_name="skills_new",
            new_name="skills",
        ),
        migrations.AlterField(
            model_name="project",
            name="skills",
            field=models.ManyToManyField(
                blank=True,
                related_name="projects",
                to="projects.skill",
                verbose_name="Навыки, необходимые проекту",
            ),
        ),
    ]
