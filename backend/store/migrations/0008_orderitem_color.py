from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [('store', '0007_audit_fixes_media_idempotency')]
    operations = [migrations.AddField(model_name='orderitem', name='color',
        field=models.CharField(blank=True, max_length=60))]
