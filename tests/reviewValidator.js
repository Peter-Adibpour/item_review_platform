/**
 * Validates a submitted review score.
 * Must be an integer between 1 and 5 inclusive.
 */
function validateReviewScore(score) {
    if (!Number.isInteger(score)) return false;
    if (score < 1 || score > 5) return false;
    return true;
}

module.exports = { validateReviewScore };