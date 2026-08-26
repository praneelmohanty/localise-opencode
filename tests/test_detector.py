"""Tests for detector module."""

from local_llm.detector import LM_STUDIO_PORTS, detect_lm_studio, scan_ports


def test_default_ports():
    """Test default LM Studio ports are defined."""
    assert 1234 in LM_STUDIO_PORTS
    assert 8080 in LM_STUDIO_PORTS


def test_detect_lm_studio_returns_none_when_not_running():
    """Test detection returns None when server not running."""
    # Use a port that's definitely not running
    result = detect_lm_studio(host="localhost", port=19999, timeout=0.1)
    assert result is None


def test_scan_ports_returns_empty_list():
    """Test scan returns empty list when no servers running."""
    # Use ports that are definitely not running
    result = scan_ports(ports=[19999])
    assert result == []
