import subprocess
import pytest
from unittest.mock import patch, MagicMock

from eppo_metrics_sync.eppo_metrics_sync import ASYNC_API_ENDPOINT, EppoMetricsSync

pytest_plugins = ["pytester"]

@pytest.fixture
def run_cli():
    def runner(args):
        result = subprocess.run(['python3', '-m', 'eppo_metrics_sync', *args], 
                                stdout=subprocess.PIPE, 
                                stderr=subprocess.PIPE, 
                                text=True)
        return result
    return runner

def test_cli_dryrun_option(run_cli):
    result = run_cli(['tests/yaml/valid', '--dryrun'])
    assert result.returncode == 0

def test_cli_invalid_directory(run_cli):
    result = run_cli(['tests/yaml/invalid'])
    assert result.returncode != 0


class TestIsCertifiedParam:
    """Tests for the is_certified query parameter (--no-certify flag)."""

    def _submit_sync(self, mock_post, is_certified=True, allow_upgrades=False):
        """
        Run a sync against a mocked async submission that already reports
        success, so no status polling is needed, and return the submitted URL
        """

        response = MagicMock(status_code=202)
        response.json.return_value = {
            'id': 1, 'sync_tag': 'test-tag', 'status': 'success'
        }
        mock_post.return_value = response

        EppoMetricsSync(
            directory='tests/yaml/valid',
            is_certified=is_certified,
            allow_upgrades=allow_upgrades,
        ).sync()

        return mock_post.call_args[0][0]

    @patch.dict('os.environ', {'EPPO_API_KEY': 'test-key', 'EPPO_SYNC_TAG': 'test-tag'})
    @patch('eppo_metrics_sync.eppo_metrics_sync.requests.post')
    def test_default_does_not_send_is_certified(self, mock_post):
        url = self._submit_sync(mock_post, is_certified=True)
        assert url == ASYNC_API_ENDPOINT

    @patch.dict('os.environ', {'EPPO_API_KEY': 'test-key', 'EPPO_SYNC_TAG': 'test-tag'})
    @patch('eppo_metrics_sync.eppo_metrics_sync.requests.post')
    def test_no_certify_sends_is_certified_false(self, mock_post):
        url = self._submit_sync(mock_post, is_certified=False)
        assert url == f'{ASYNC_API_ENDPOINT}?is_certified=false'

    @patch.dict('os.environ', {'EPPO_API_KEY': 'test-key', 'EPPO_SYNC_TAG': 'test-tag'})
    @patch('eppo_metrics_sync.eppo_metrics_sync.requests.post')
    def test_allow_upgrades_without_no_certify(self, mock_post):
        url = self._submit_sync(mock_post, is_certified=True, allow_upgrades=True)
        assert url == f'{ASYNC_API_ENDPOINT}?allow_upgrades=true'

    @patch.dict('os.environ', {'EPPO_API_KEY': 'test-key', 'EPPO_SYNC_TAG': 'test-tag'})
    @patch('eppo_metrics_sync.eppo_metrics_sync.requests.post')
    def test_no_certify_with_allow_upgrades(self, mock_post):
        url = self._submit_sync(mock_post, is_certified=False, allow_upgrades=True)
        assert url == f'{ASYNC_API_ENDPOINT}?allow_upgrades=true&is_certified=false'
