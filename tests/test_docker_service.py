import unittest

from unittest.mock import patch
from requests.exceptions import Timeout, ConnectionError

from services import docker_service


class TestDockerService(unittest.TestCase):

    @patch("services.docker_service.client")
    def test_container_logs_timeout(self, mock_client):

        container = mock_client.containers.get.return_value

        container.logs.side_effect = Timeout(
            "Docker API request timed out"
        )

        result = docker_service.get_container_logs(
            "test-container",
            lines=10
        )

        self.assertIsInstance(result, str)

        self.assertEqual(
            result,
            "Network error occurred while retrieving container logs."
        )

        container.logs.assert_called_once()

    @patch("services.docker_service.client")
    def test_detect_errors_connection_failure(self, mock_client):

        container = mock_client.containers.get.return_value

        container.logs.side_effect = ConnectionError(
            "Docker API connection failed"
        )

        result = docker_service.detect_errors(
            "test-container",
            lines=10
        )

        self.assertIsInstance(result, dict)

        self.assertIn("error", result)

        container.logs.assert_called_once()


if __name__ == "__main__":
    unittest.main()