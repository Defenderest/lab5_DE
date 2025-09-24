import unittest
import tempfile
import shutil
import os
import json
from unittest.mock import patch
from job import run_job


class TestJob(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.date = "2022-10-10"
        self.feature = "test_metal"
        self.target_path = os.path.join(self.test_dir, self.feature, self.date)
        self.mock_data = [[
            {"metal": "Test", "price": 1000},
            {"metal": "Test1", "price": 9999}
        ]]

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    @patch('job.fetch_from_firebase')
    def test_job_creates_directory_and_file_on_success(self, mock_fetch):
        mock_fetch.return_value = self.mock_data

        run_job(self.date, self.feature, self.test_dir)

        self.assertTrue(os.path.isdir(self.target_path))

        expected_file = os.path.join(self.target_path, f"{self.date}.json")
        self.assertTrue(os.path.exists(expected_file))

        with open(expected_file, 'r') as f:
            content = json.load(f)
        self.assertEqual(content, self.mock_data[0])

        mock_fetch.assert_called_once_with(self.date, self.feature)

    @patch('job.fetch_from_firebase')
    def test_job_is_idempotent(self, mock_fetch):
        mock_fetch.return_value = self.mock_data

        os.makedirs(self.target_path)
        stale_file_path = os.path.join(self.target_path, "stale_file.txt")
        with open(stale_file_path, 'w') as f:
            f.write("old data")

        self.assertTrue(os.path.exists(stale_file_path))

        run_job(self.date, self.feature, self.test_dir)

        self.assertFalse(os.path.exists(stale_file_path))

        expected_file = os.path.join(self.target_path, f"{self.date}.json")
        self.assertTrue(os.path.exists(expected_file))

    @patch('job.fetch_from_firebase')
    def test_job_handles_no_data_found(self, mock_fetch):
        mock_fetch.return_value = []

        run_job(self.date, self.feature, self.test_dir)

        self.assertTrue(os.path.isdir(self.target_path))

        self.assertEqual(len(os.listdir(self.target_path)), 0)


if __name__ == '__main__':
    unittest.main()