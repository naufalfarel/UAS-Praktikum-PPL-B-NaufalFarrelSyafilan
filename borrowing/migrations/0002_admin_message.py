from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('borrowing','0001_initial')]
    operations = [
        migrations.AddField(
            model_name='borrow',
            name='admin_message',
            field=models.TextField(blank=True, verbose_name='Pesan Admin'),
        ),
    ]
