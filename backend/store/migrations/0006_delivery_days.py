from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies=[('store','0005_perf_indexes')]
    operations=[
        migrations.AddField(model_name='sitesettings',name='delivery_days_min',field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name='sitesettings',name='delivery_days_max',field=models.PositiveIntegerField(default=0)),
    ]
