import sys
import os
import pytest
from unittest.mock import MagicMock

# Add streamlit-version directory to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "streamlit-version"))

from utils import webrtc_utils

mock_st = MagicMock()


class TestWebRTCConfig:
    @pytest.fixture(autouse=True)
    def isolate_config(self, monkeypatch):
        monkeypatch.setattr(webrtc_utils, "st", mock_st)
        monkeypatch.setattr(webrtc_utils, "Client", MagicMock())
        mock_st.secrets = {}

    def test_default_ice_servers(self):
        """Test that default Google STUN servers are returned when no secrets exist"""
        # Ensure secrets are empty
        mock_st.secrets = {}
        
        # Reload module to re-run top-level code if needed, 
        # BUT get_ice_servers is a function, so we can just call it.
        # However, RTC_CONFIGURATION is a constant set at import time.
        # We should test get_ice_servers() directly content.
        
        ice_servers = webrtc_utils.get_ice_servers()
        assert len(ice_servers) > 0
        # Check defaults
        found_google = any("stun.l.google.com" in s["urls"][0] for s in ice_servers)
        assert found_google

    def test_secrets_ice_servers(self):
        """Test that iceServers from secrets are used if present"""
        mock_secrets = {
            "webrtc": {
                "iceServers": [{"urls": ["stun:mock.stun.server"]}]
            }
        }
        mock_st.secrets = mock_secrets
        
        ice_servers = webrtc_utils.get_ice_servers()
        assert len(ice_servers) == 1
        assert ice_servers[0]["urls"] == ["stun:mock.stun.server"]

    def test_twilio_integration(self):
        """Test that Twilio client is called when Twilio credentials are provided"""
        mock_secrets = {
            "webrtc": {
                "twilio": {
                    "account_sid": "AC123",
                    "auth_token": "token123"
                }
            }
        }
        mock_st.secrets = mock_secrets
                
        MockClient = webrtc_utils.Client
        mock_instance = MockClient.return_value
        mock_token = mock_instance.tokens.create.return_value
        mock_token.ice_servers = [{"urls": "turn:mock.twilio.turn"}]
            
        ice_servers = webrtc_utils.get_ice_servers()
        
        # Check if Client was initialized with correct creds
        MockClient.assert_called_with("AC123", "token123")
        # Check if we got the ice_servers from the token
        assert ice_servers == [{"urls": "turn:mock.twilio.turn"}]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
