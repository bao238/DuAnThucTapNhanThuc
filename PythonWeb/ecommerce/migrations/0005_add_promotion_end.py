from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [
        ('ecommerce', '0004_alter_review_options_alter_review_unique_together'),
    ]

    operations = [
        migrations.AddField(
            model_name='product',
            name='promotion_end',
            field=models.DateTimeField(null=True, blank=True),
        ),
    ] 