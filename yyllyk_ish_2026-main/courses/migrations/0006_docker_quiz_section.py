from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("courses", "0005_quizretakepermission"),
    ]

    operations = [
        migrations.AlterField(
            model_name="quizattempt",
            name="section",
            field=models.CharField(
                choices=[
                    ("git", "Git"),
                    ("github", "GitHub"),
                    ("docker", "Docker"),
                ],
                max_length=10,
            ),
        ),
        migrations.AlterField(
            model_name="quizretakepermission",
            name="section",
            field=models.CharField(
                choices=[
                    ("git", "Git"),
                    ("github", "GitHub"),
                    ("docker", "Docker"),
                ],
                max_length=10,
            ),
        ),
    ]
