"""Exercise API failure handling without trained model artifacts."""
import asyncio
import unittest
from unittest.mock import patch

import numpy as np
from fastapi import HTTPException

from app import main


class Classifier:
    def predict_proba(self, _features):
        return np.array([[0.7, 0.2, 0.1]])


class Encoder:
    def inverse_transform(self, indices):
        return np.array(["rice", "corn", "beans"])[indices]


class FailedRegressor:
    def predict(self, _features):
        raise ValueError("model error")


class PredictionErrorTest(unittest.TestCase):
    def test_regression_failure_returns_error_instead_of_zero_yield(self):
        request = main.PredictionRequest(N=90, P=42, K=43, temperature=20,
                                         humidity=80, ph=6.5, rainfall=200, area=1)
        with (
            patch.multiple(main, models_loaded=True, classifier_model=Classifier(),
                           label_encoder=Encoder(), regressor_model=FailedRegressor(), create=True),
            self.assertRaises(HTTPException) as raised,
        ):
            asyncio.run(main.predict_crop(request))
        self.assertEqual(raised.exception.status_code, 503)
        self.assertNotIn("model error", raised.exception.detail)


if __name__ == "__main__":
    unittest.main()
