from __future__ import annotations

import os
import sys
import pytest

# Mock init_firebase before importing app
# This must happen before app.main is imported
def mock_init_firebase():
    """Mock Firebase initialization - do nothing for tests."""
    pass

# Patch the function in the module before it's imported
import app.core.firebase as firebase_module
firebase_module.init_firebase = mock_init_firebase

# Set environment variables to avoid errors if they're checked
os.environ.setdefault("__firebase_config", '{}')
os.environ.setdefault("__app_id", "test-app-id")

