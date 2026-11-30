"""
Training script for the RoleMatch Job Recommendation Model.
Fits the TF-IDF vectorizer on the processed job postings dataset and
serializes the trained model artifact and metadata into models/.
"""

from src.recommender import JobRecommender, DEFAULT_MODEL_PATH, DEFAULT_METADATA_PATH


def train_and_save_model(
    dataset_path: str = "data/processed/clean_jobs.csv",
    model_path: str = DEFAULT_MODEL_PATH,
    metadata_path: str = DEFAULT_METADATA_PATH,
):
    recommender = JobRecommender(dataset_path=dataset_path, model_path=None)
    metadata = recommender.save_model(model_path=model_path, metadata_path=metadata_path)
    print(f"Saved trained model to {model_path}")
    print(f"Saved model metadata to {metadata_path}")
    print(
        f"Jobs: {metadata['num_jobs']} | "
        f"Vocab size: {metadata['vocab_size']} | "
        f"Matrix shape: {metadata['tfidf_matrix_shape']}"
    )
    return metadata


if __name__ == "__main__":
    train_and_save_model()
