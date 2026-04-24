"""Test suite for FastAPI app endpoints using AAA (Arrange-Act-Assert) pattern"""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint"""

    def test_get_activities_success(self, client):
        """Test retrieving all activities returns 200 with proper structure"""
        # Arrange: No prior state needed, fixtures handle setup

        # Act: Make GET request
        response = client.get("/activities")

        # Assert: Verify response structure and data
        assert response.status_code == 200
        activities_data = response.json()
        assert "Chess Club" in activities_data
        assert "Programming Class" in activities_data
        assert "Basketball Team" in activities_data
        assert activities_data["Chess Club"]["description"]
        assert activities_data["Chess Club"]["schedule"]
        assert activities_data["Chess Club"]["max_participants"]
        assert isinstance(activities_data["Chess Club"]["participants"], list)

    def test_get_activities_contains_participants(self, client):
        """Test that activities include current participant list"""
        # Arrange: (already set up by fixture)

        # Act: Fetch activities
        response = client.get("/activities")

        # Assert: Verify participants are included
        activities_data = response.json()
        assert activities_data["Chess Club"]["participants"] == ["michael@mergington.edu", "daniel@mergington.edu"]
        assert activities_data["Basketball Team"]["participants"] == []


class TestRootRedirect:
    """Tests for GET / endpoint"""

    def test_root_redirects_to_static_index(self, client):
        """Test that root endpoint redirects to /static/index.html"""
        # Arrange: (no preparation needed)

        # Act: Make GET request to root
        response = client.get("/", follow_redirects=False)

        # Assert: Verify redirect response
        assert response.status_code == 307
        assert response.headers["location"] == "/static/index.html"


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""

    def test_signup_success(self, client):
        """Test successful signup for an activity"""
        # Arrange: Prepare test data
        activity_name = "Chess Club"
        email = "newstudent@mergington.edu"

        # Act: Sign up for activity
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert: Verify signup was successful
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == f"Signed up {email} for {activity_name}"

    def test_signup_adds_participant_to_list(self, client):
        """Test that signup adds email to participants list"""
        # Arrange: Get current participant count
        response_before = client.get("/activities")
        chess_participants_before = response_before.json()["Chess Club"]["participants"]
        initial_count = len(chess_participants_before)

        email = "newstudent@mergington.edu"

        # Act: Sign up
        client.post("/activities/Chess Club/signup", params={"email": email})

        # Assert: Verify participant was added
        response_after = client.get("/activities")
        chess_participants_after = response_after.json()["Chess Club"]["participants"]
        assert len(chess_participants_after) == initial_count + 1
        assert email in chess_participants_after

    def test_signup_activity_not_found(self, client):
        """Test signup for non-existent activity returns 404"""
        # Arrange: Use non-existent activity name
        activity_name = "Non-Existent Activity"
        email = "test@mergington.edu"

        # Act: Attempt to sign up
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert: Verify 404 error
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"

    def test_signup_already_signed_up(self, client):
        """Test signup fails when student already registered"""
        # Arrange: Student already in participants
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already signed up

        # Act: Attempt to sign up again
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )

        # Assert: Verify 400 bad request error
        assert response.status_code == 400
        assert response.json()["detail"] == "Student already signed up"

    def test_signup_missing_email_parameter(self, client):
        """Test signup fails when email parameter is missing"""
        # Arrange: Prepare request without email

        # Act: Make request without email param
        response = client.post("/activities/Chess Club/signup")

        # Assert: Verify validation error
        assert response.status_code == 422  # Validation error


class TestRemoveParticipant:
    """Tests for DELETE /activities/{activity_name}/participants endpoint"""

    def test_remove_participant_success(self, client):
        """Test successful removal of participant from activity"""
        # Arrange: Participant to remove
        activity_name = "Chess Club"
        email = "michael@mergington.edu"

        # Act: Remove participant
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )

        # Assert: Verify removal was successful
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == f"Removed {email} from {activity_name}"

    def test_remove_participant_actually_removes(self, client):
        """Test that remove actually deletes participant from list"""
        # Arrange: Get initial participant count
        response_before = client.get("/activities")
        chess_participants_before = response_before.json()["Chess Club"]["participants"]
        initial_count = len(chess_participants_before)
        email = "michael@mergington.edu"

        # Act: Remove participant
        client.delete(
            "/activities/Chess Club/participants",
            params={"email": email}
        )

        # Assert: Verify participant was removed
        response_after = client.get("/activities")
        chess_participants_after = response_after.json()["Chess Club"]["participants"]
        assert len(chess_participants_after) == initial_count - 1
        assert email not in chess_participants_after

    def test_remove_participant_activity_not_found(self, client):
        """Test remove fails for non-existent activity"""
        # Arrange: Use non-existent activity
        activity_name = "Non-Existent Activity"
        email = "test@mergington.edu"

        # Act: Attempt to remove
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )

        # Assert: Verify 404 error
        assert response.status_code == 404
        assert response.json()["detail"] == "Activity not found"

    def test_remove_participant_not_found(self, client):
        """Test remove fails when participant not in activity"""
        # Arrange: Email not in participants list
        activity_name = "Chess Club"
        email = "nonexistent@mergington.edu"

        # Act: Attempt to remove
        response = client.delete(
            f"/activities/{activity_name}/participants",
            params={"email": email}
        )

        # Assert: Verify 404 error
        assert response.status_code == 404
        assert response.json()["detail"] == "Participant not found"

    def test_remove_participant_missing_email_parameter(self, client):
        """Test remove fails when email parameter is missing"""
        # Arrange: Prepare request without email

        # Act: Make request without email param
        response = client.delete("/activities/Chess Club/participants")

        # Assert: Verify validation error
        assert response.status_code == 422  # Validation error
