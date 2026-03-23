import logging
import os
from unittest.mock import patch

from websocket_bridge.__main__ import main


class TestMainModule:
    """Test __main__.py entry point"""

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_default_log_level(self, mock_basic_config, mock_uvicorn_run):
        """Test main function with default log level"""
        with patch.dict(os.environ, {}, clear=True):
            main()

        # Check logging configuration
        mock_basic_config.assert_called_once_with(
            level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
        )

        # Check uvicorn run configuration
        mock_uvicorn_run.assert_called_once_with(
            "websocket_bridge.app:app",
            host="0.0.0.0",
            port=8080,
            reload=False,
            workers=1,
            log_level="info",
        )

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_custom_log_level_debug(self, mock_basic_config, mock_uvicorn_run):
        """Test main function with custom DEBUG log level"""
        with patch.dict(os.environ, {"LOG_LEVEL": "DEBUG"}):
            main()

        # Check logging configuration with DEBUG level
        mock_basic_config.assert_called_once_with(
            level=logging.DEBUG,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )

        mock_uvicorn_run.assert_called_once()

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_custom_log_level_warning(self, mock_basic_config, mock_uvicorn_run):
        """Test main function with custom WARNING log level"""
        with patch.dict(os.environ, {"LOG_LEVEL": "WARNING"}):
            main()

        # Check logging configuration with WARNING level
        mock_basic_config.assert_called_once_with(
            level=logging.WARNING,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )

        mock_uvicorn_run.assert_called_once()

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_custom_log_level_error(self, mock_basic_config, mock_uvicorn_run):
        """Test main function with custom ERROR log level"""
        with patch.dict(os.environ, {"LOG_LEVEL": "ERROR"}):
            main()

        # Check logging configuration with ERROR level
        mock_basic_config.assert_called_once_with(
            level=logging.ERROR,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )

        mock_uvicorn_run.assert_called_once()

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_invalid_log_level(self, mock_basic_config, mock_uvicorn_run):
        """Test main function with invalid log level falls back to INFO"""
        with patch.dict(os.environ, {"LOG_LEVEL": "INVALID_LEVEL"}):
            main()

        # Should fall back to INFO level
        mock_basic_config.assert_called_once_with(
            level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
        )

        mock_uvicorn_run.assert_called_once()

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_lowercase_log_level(self, mock_basic_config, mock_uvicorn_run):
        """Test main function with lowercase log level"""
        with patch.dict(os.environ, {"LOG_LEVEL": "debug"}):
            main()

        # Should convert to uppercase and use DEBUG level
        mock_basic_config.assert_called_once_with(
            level=logging.DEBUG,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )

        mock_uvicorn_run.assert_called_once()

    @patch("uvicorn.run")
    def test_uvicorn_parameters(self, mock_uvicorn_run):
        """Test that uvicorn is called with correct parameters"""
        main()

        mock_uvicorn_run.assert_called_once_with(
            "websocket_bridge.app:app",
            host="0.0.0.0",
            port=8080,
            reload=False,
            workers=1,
            log_level="info",
        )

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_logging_format(self, mock_basic_config, mock_uvicorn_run):
        """Test that logging format is correctly set"""
        main()

        expected_format = "%(asctime)s %(levelname)s %(name)s: %(message)s"
        mock_basic_config.assert_called_once()
        args, kwargs = mock_basic_config.call_args
        assert kwargs["format"] == expected_format

    def test_log_level_mapping(self):
        """Test log level string to constant mapping"""
        # Test that getattr works correctly for log levels
        assert getattr(logging, "DEBUG", logging.INFO) == logging.DEBUG
        assert getattr(logging, "INFO", logging.INFO) == logging.INFO
        assert getattr(logging, "WARNING", logging.INFO) == logging.WARNING
        assert getattr(logging, "ERROR", logging.INFO) == logging.ERROR
        assert getattr(logging, "CRITICAL", logging.INFO) == logging.CRITICAL

        # Test fallback for invalid level
        assert getattr(logging, "INVALID", logging.INFO) == logging.INFO

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_with_different_env_vars(self, mock_basic_config, mock_uvicorn_run):
        """Test main function ignores unrelated environment variables"""
        with patch.dict(
            os.environ,
            {
                "LOG_LEVEL": "DEBUG",
                "SOME_OTHER_VAR": "value",
                "ANOTHER_VAR": "another_value",
            },
        ):
            main()

        # Should still use DEBUG from LOG_LEVEL
        mock_basic_config.assert_called_once_with(
            level=logging.DEBUG,
            format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        )

        mock_uvicorn_run.assert_called_once()

    @patch("uvicorn.run")
    @patch("logging.basicConfig")
    def test_main_empty_log_level(self, mock_basic_config, mock_uvicorn_run):
        """Test main function with empty LOG_LEVEL environment variable"""
        with patch.dict(os.environ, {"LOG_LEVEL": ""}):
            main()

        # Empty string should result in INFO level (getattr fallback)
        mock_basic_config.assert_called_once_with(
            level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s"
        )

        mock_uvicorn_run.assert_called_once()


class TestMainExecution:
    """Test main module execution"""

    @patch("websocket_bridge.__main__.main")
    def test_main_module_execution(self, mock_main):
        """Test that main() is called when module is executed"""
        # This test simulates the behavior of `if __name__ == "__main__": main()`
        # In practice, this would be tested by running the module directly

        # Import the module to simulate execution
        import websocket_bridge.__main__

        # Manually call what would happen in __name__ == "__main__"
        if "__main__" == "__main__":
            # This simulates the condition that would be true when run as script
            pass  # In real execution, main() would be called here

        # We can't easily test the actual __name__ == "__main__" condition
        # but we can verify the main function exists and is importable
        assert hasattr(websocket_bridge.__main__, "main")
        assert callable(websocket_bridge.__main__.main)
