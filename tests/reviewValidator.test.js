const { validateReviewScore } = require('./reviewValidator');

describe('Review Score Validation Tests', () => {
    // Equivalence Partitioning (EP)
    test('test_valid_midrange_score: a standard 3-star score should return true', () => {
        expect(validateReviewScore(3)).toBe(true);
    });

    test('test_invalid_high_score: a score well above 5 should return false', () => {
        expect(validateReviewScore(8)).toBe(false);
    });

    // Boundary Value Analysis (BVA)
    test('test_boundary_exact_one: exactly 1 star should return true', () => {
        expect(validateReviewScore(1)).toBe(true);
    });

    test('test_boundary_exact_five: exactly 5 stars should return true', () => {
        expect(validateReviewScore(5)).toBe(true);
    });

    test('test_boundary_zero_score: exactly 0 stars should return false', () => {
        expect(validateReviewScore(0)).toBe(false);
    });
});