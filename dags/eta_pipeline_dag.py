from airflow import DAG
from airflow.operators.python import PythonOperator
from pyspark.sql import SparkSession
from datetime import datetime



dag = DAG(
    dag_id="eta_pipeline_dag",
    start_date=datetime(2024, 1, 1),
    schedule_interval=None,
    catchup=False
)


def load_data_task(**context):
    from pyspark.sql import SparkSession

    spark = SparkSession.builder \
        .appName("ETA_Load_Data") \
        .getOrCreate()

    df = spark.read.parquet("data/dataset.parquet")

    context["ti"].xcom_push(key="raw_df", value=df)


load_data = PythonOperator(
    task_id="load_data",
    python_callable=load_data_task,
    provide_context=True,
    dag=dag
)


def cleaning_data_task(**context):
    from pyspark.sql import functions as F

    df = context["ti"].xcom_pull(
        task_ids="load_data",
        key="raw_df"
    )

    selected_df = df.select(
        "PULocationID",
        "DOLocationID",
        "trip_distance",
        "fare_amount",
        "trip_duration_min"
    )

    cleaned_df = selected_df.dropna().filter(
        (F.col("trip_distance") > 0) &
        (F.col("fare_amount") > 0) &
        (F.col("trip_duration_min") > 0)
    )

    context["ti"].xcom_push(key="clean_df", value=cleaned_df)


cleaning_data = PythonOperator(
    task_id="clean_data",
    python_callable=cleaning_data_task,
    provide_context=True,
    dag=dag
)


load_data >> cleaning_data
