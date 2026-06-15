from django.db import migrations


def create_missing_user_m2m_tables(apps, schema_editor):
    app_user = apps.get_model("catalog", "AppUser")
    with schema_editor.connection.cursor() as cursor:
        existing_tables = set(schema_editor.connection.introspection.table_names(cursor))

    for field in app_user._meta.local_many_to_many:
        through_model = field.remote_field.through
        table_name = through_model._meta.db_table
        if table_name not in existing_tables:
            schema_editor.create_model(through_model)
            existing_tables.add(table_name)


class Migration(migrations.Migration):
    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(create_missing_user_m2m_tables, migrations.RunPython.noop),
    ]
