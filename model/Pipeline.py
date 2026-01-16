from pyspark.sql import SparkSession
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, VectorAssembler
from pyspark.ml.regression import GBTRegressor


spark = SparkSession.builder \
    .appName("TransportProject") \
    .config("spark.sql.parquet.inferTimestampNTZ.enabled", "false") \
    .config("spark.sql.timestampType", "TIMESTAMP_LTZ") \
    .getOrCreate()


#loding data
def load_data(spark):
    df = spark.read.parquet("data/dataset.parquet")
    return df


#cleaning data
def data_cleaning(df):
    df_clean = df.dropna()
    return df_clean




def train_gbt_model(train_df):
    
    indexer = StringIndexer(
        inputCols=["PULocationID", "DOLocationID"],
        outputCols=["PU_idx", "DO_idx"],
        handleInvalid="keep"
    )

    
    assembler = VectorAssembler(
        inputCols=["PU_idx", "DO_idx", "trip_distance", "fare_amount"],
        outputCol="features",
        handleInvalid="skip"
    )

    
    gbt = GBTRegressor(
        featuresCol="features",
        labelCol="trip_duration_min",
        maxDepth=5,
        maxIter=50,
        maxBins=300,
        seed=42
    )

    
    pipeline = Pipeline(stages=[indexer, assembler, gbt])

    
    pipeline_model = pipeline.fit(train_df)

    return pipeline_model
