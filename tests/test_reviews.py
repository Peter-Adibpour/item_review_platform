import time
import pytest
from unittest.mock import MagicMock
from app.services.reviews import submit_review, get_average_rating

import sys

# --- Equivalence Partitioning (EP) Tests ---

def test_ep_valid_review_submission():
    # EP-derived: Tests a standard valid input from the middle of the valid partition (3 stars)
    mock_db = MagicMock()
    result = submit_review(mock_db, item_id=101, rating=3, comment="Great item!")
    
    assert result is True
    # Test double assertion: verify the mock database was called correctly
    mock_db.execute.assert_called_once()

def test_ep_invalid_high_rating():
    # EP-derived: Tests a standard invalid input well outside the valid partition
    mock_db = MagicMock()
    with pytest.raises(ValueError, match="Rating must be between 1 and 5"):
        submit_review(mock_db, item_id=101, rating=10)

# --- Boundary Value Analysis (BVA) Tests ---

def test_bva_exact_minimum_rating():
    # BVA-derived: Tests exactly on the lower valid boundary (1 star)
    mock_db = MagicMock()
    assert submit_review(mock_db, item_id=101, rating=1) is True

def test_bva_exact_maximum_rating():
    # BVA-derived: Tests exactly on the upper valid boundary (5 stars)
    mock_db = MagicMock()
    assert submit_review(mock_db, item_id=101, rating=5) is True

def test_bva_just_below_minimum():
    # BVA-derived: Tests just outside the lower valid boundary (0 stars)
    mock_db = MagicMock()
    with pytest.raises(ValueError, match="Rating must be between 1 and 5"):
        submit_review(mock_db, item_id=101, rating=0)

def test_bva_just_above_maximum():
    # BVA-derived: Tests just outside the upper valid boundary (6 stars)
    mock_db = MagicMock()
    with pytest.raises(ValueError, match="Rating must be between 1 and 5"):
        submit_review(mock_db, item_id=101, rating=6)


# --- HW 6: Portion of the test suite to pytest framework ---

# --- Functional Test ---
def test_functional_get_average_rating_valid_input():
    # Verifies the feature's expected behavior for valid input
    mock_db = MagicMock()
    # Mock the database returning two reviews: a 4-star and a 5-star
    mock_db.execute.return_value.fetchall.return_value = [
        MagicMock(rating=4), MagicMock(rating=5)
    ]
    
    result = get_average_rating(item_id=101, db_session=mock_db)
    
    # Assert functional correctness
    assert result == 4.5

# --- Non-Functional Test (Performance) ---
# THRESHOLD: The average rating calculation must complete in under 50ms for 1,000 reviews.
def test_nfr_performance_get_average_rating():
    mock_db = MagicMock()
    # Simulate a heavy load of 1,000 reviews being returned from the database
    mock_db.execute.return_value.fetchall.return_value = [MagicMock(rating=5)] * 1000
    
    start_time = time.perf_counter()
    get_average_rating(item_id=101, db_session=mock_db)
    end_time = time.perf_counter()
    
    # Calculate duration in milliseconds
    execution_time_ms = (end_time - start_time) * 1000
    
    # Assert against the measurable threshold
    assert execution_time_ms < 50, f"Performance NFR failed: calculation took {execution_time_ms:.2f}ms"


# --- Activity: Small Commits, Safe Merges ---
def test_feature_flag_disabled_by_default():
    from app.services.reviews import ENABLE_ADVANCED_SCORING
    assert ENABLE_ADVANCED_SCORING is False

