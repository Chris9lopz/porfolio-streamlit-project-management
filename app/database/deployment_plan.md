# Plan de Despliegue

## Local

1. Crear entorno virtual Python 3.11+.
2. Instalar `requirements.txt`.
3. Ejecutar `streamlit run app/main.py`.
4. Usar `APP_DATA_DIR` si se desea guardar CSVs fuera de `data/`.

## Streamlit in Snowflake

1. Ejecutar `snowflake_ddl.sql` en la base y esquema objetivo.
2. Ejecutar `seed_data.sql` para estados y datos iniciales.
3. Configurar secretos de Snowflake en el entorno de Streamlit.
4. Establecer `APP_REPOSITORY=snowflake`.
5. Completar las operaciones `MERGE` transaccionales en `SnowflakeRepository` para escritura productiva.
6. Publicar la app manteniendo `app/services` y `app/business_rules` sin cambios.
