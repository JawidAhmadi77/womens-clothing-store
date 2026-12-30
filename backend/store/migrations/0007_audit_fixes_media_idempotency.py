from django.db import migrations, models

def forwards(apps, schema_editor):
    # TiDB: DDL is non-atomic and ADD COLUMN ... UNIQUE is unsupported, so every
    # step is idempotent (safe to re-run after a partial failure).
    conn = schema_editor.connection
    with conn.cursor() as c:
        def table_exists(name):
            c.execute("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s", [name]); return c.fetchone()[0] > 0
        def column_exists(table, col):
            c.execute("SELECT COUNT(*) FROM information_schema.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s AND COLUMN_NAME=%s", [table, col]); return c.fetchone()[0] > 0
        def index_exists(table, idx):
            c.execute("SELECT COUNT(*) FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s AND INDEX_NAME=%s", [table, idx]); return c.fetchone()[0] > 0
        if conn.vendor == 'mysql':
            if not table_exists('store_mediaasset'):
                c.execute("CREATE TABLE store_mediaasset (id BIGINT AUTO_INCREMENT PRIMARY KEY, `key` VARCHAR(80) NOT NULL UNIQUE, kind VARCHAR(20) NOT NULL DEFAULT 'product', content_type VARCHAR(40) NOT NULL DEFAULT 'image/jpeg', data LONGBLOB NOT NULL, width INT UNSIGNED NOT NULL DEFAULT 0, height INT UNSIGNED NOT NULL DEFAULT 0, size_bytes INT UNSIGNED NOT NULL DEFAULT 0, created_at DATETIME(6) NOT NULL)")
            if not column_exists('store_customorder', 'reference_image_url'):
                c.execute("ALTER TABLE store_customorder ADD COLUMN reference_image_url VARCHAR(500) NOT NULL DEFAULT ''")
            if not column_exists('store_order', 'financially_restored'):
                c.execute("ALTER TABLE store_order ADD COLUMN financially_restored TINYINT(1) NOT NULL DEFAULT 0")
            if not column_exists('store_order', 'idempotency_key'):
                c.execute("ALTER TABLE store_order ADD COLUMN idempotency_key VARCHAR(128) NULL")
            if not index_exists('store_order', 'order_idempotency_uniq'):
                c.execute("CREATE UNIQUE INDEX order_idempotency_uniq ON store_order (idempotency_key)")
            # drop old stocknotify unique_together indexes (any unique index on product+email/phone)
            c.execute("SELECT INDEX_NAME, GROUP_CONCAT(COLUMN_NAME ORDER BY SEQ_IN_INDEX) FROM information_schema.STATISTICS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME='store_stocknotify' AND NON_UNIQUE=0 AND INDEX_NAME<>'PRIMARY' GROUP BY INDEX_NAME")
            for idx, cols in c.fetchall():
                if cols in ('product_id,email', 'product_id,phone'):
                    c.execute(f"ALTER TABLE store_stocknotify DROP INDEX `{idx}`")
        else:
            tables = conn.introspection.table_names()
            if 'store_mediaasset' not in tables:
                c.execute("CREATE TABLE store_mediaasset (id integer PRIMARY KEY AUTOINCREMENT, \"key\" varchar(80) NOT NULL UNIQUE, kind varchar(20) NOT NULL DEFAULT 'product', content_type varchar(40) NOT NULL DEFAULT 'image/jpeg', data blob NOT NULL, width integer unsigned NOT NULL DEFAULT 0, height integer unsigned NOT NULL DEFAULT 0, size_bytes integer unsigned NOT NULL DEFAULT 0, created_at datetime NOT NULL)")
            for table, col, ddl in [('store_customorder','reference_image_url',"varchar(500) NOT NULL DEFAULT ''"),('store_order','financially_restored','bool NOT NULL DEFAULT 0'),('store_order','idempotency_key','varchar(128) NULL')]:
                cols=[f.name for f in conn.introspection.get_table_description(c, table)]
                if col not in cols:
                    c.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}")
            c.execute("CREATE UNIQUE INDEX IF NOT EXISTS order_idempotency_uniq ON store_order (idempotency_key)")
            c.execute("CREATE UNIQUE INDEX IF NOT EXISTS stocknotify_product_email_uniq ON store_stocknotify (product_id, email) WHERE email <> ''")
            c.execute("CREATE UNIQUE INDEX IF NOT EXISTS stocknotify_product_phone_uniq ON store_stocknotify (product_id, phone) WHERE phone <> ''")

class Migration(migrations.Migration):
    dependencies = [('store', '0006_delivery_days')]
    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.CreateModel(name='MediaAsset', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('key', models.CharField(max_length=80, unique=True)), ('kind', models.CharField(default='product', max_length=20)), ('content_type', models.CharField(default='image/jpeg', max_length=40)), ('data', models.BinaryField()), ('width', models.PositiveIntegerField(default=0)), ('height', models.PositiveIntegerField(default=0)), ('size_bytes', models.PositiveIntegerField(default=0)), ('created_at', models.DateTimeField(auto_now_add=True))]),
                migrations.AlterUniqueTogether(name='stocknotify', unique_together=set()),
                migrations.AddField(model_name='customorder', name='reference_image_url', field=models.CharField(blank=True, max_length=500)),
                migrations.AddField(model_name='order', name='financially_restored', field=models.BooleanField(default=False)),
                migrations.AddField(model_name='order', name='idempotency_key', field=models.CharField(blank=True, db_index=True, max_length=128, null=True)),
                migrations.AlterField(model_name='category', name='name_ps', field=models.CharField(default='', max_length=120)),
                migrations.AlterField(model_name='customorder', name='status', field=models.CharField(choices=[('new','New'),('confirmed','Confirmed'),('sewing','Sewing'),('ready','Ready'),('delivered','Delivered'),('cancelled','Cancelled')], default='new', max_length=20)),
                migrations.AlterField(model_name='product', name='desc_ps', field=models.TextField(blank=True, default='')),
                migrations.AlterField(model_name='product', name='name_ps', field=models.CharField(default='', max_length=200)),
                migrations.AlterField(model_name='pushsubscription', name='lang', field=models.CharField(default='en', max_length=5)),
                migrations.AlterField(model_name='sitesettings', name='delivery_note_ps', field=models.CharField(blank=True, default='', max_length=300)),
                migrations.AlterField(model_name='sitesettings', name='payment_instructions_ps', field=models.TextField(blank=True, default='')),
                migrations.AddConstraint(model_name='stocknotify', constraint=models.UniqueConstraint(condition=models.Q(('email',''), _negated=True), fields=('product','email'), name='stocknotify_product_email_uniq')),
                migrations.AddConstraint(model_name='stocknotify', constraint=models.UniqueConstraint(condition=models.Q(('phone',''), _negated=True), fields=('product','phone'), name='stocknotify_product_phone_uniq')),
                migrations.AddConstraint(model_name='order', constraint=models.UniqueConstraint(fields=('idempotency_key',), name='order_idempotency_uniq')),
            ],
            database_operations=[migrations.RunPython(forwards, migrations.RunPython.noop)],
        ),
    ]
