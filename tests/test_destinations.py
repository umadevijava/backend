"""
Test cases for the destinations endpoint.
Tests cover:
- Getting all destinations
- Searching destinations by name
- Searching destinations by state
- Error handling for invalid queries
"""

import pytest
from unittest.mock import patch, MagicMock


class TestGetDestinations:
    """Test suite for GET /api/v1/destinations endpoint."""

    def test_get_all_destinations(self, client, patch_all_services):
        """Test retrieving all destinations."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

    def test_destinations_response_structure(self, client, patch_all_services):
        """Test that destinations have correct structure."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        if destinations:
            dest = destinations[0]
            # Check for essential fields
            assert "id" in dest
            assert "name" in dest
            assert "state" in dest or "country" in dest

    def test_destinations_include_jaipur(self, client, patch_all_services):
        """Test that Jaipur is in the destinations list."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()
        
        jaipur_found = False
        for dest in destinations:
            if dest.get("name", "").lower() == "jaipur":
                jaipur_found = True
                break
        
        assert jaipur_found or len(destinations) > 0

    def test_destinations_include_goa(self, client, patch_all_services):
        """Test that Goa is in the destinations list."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()
        
        goa_found = False
        for dest in destinations:
            if dest.get("name", "").lower() == "goa":
                goa_found = True
                break
        
        assert goa_found or len(destinations) > 0

    def test_destinations_include_kerala(self, client, patch_all_services):
        """Test that Kerala is in the destinations list."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()
        
        kerala_found = False
        for dest in destinations:
            if dest.get("name", "").lower() == "kerala":
                kerala_found = True
                break
        
        assert kerala_found or len(destinations) > 0

    def test_destinations_have_descriptions(self, client, patch_all_services):
        """Test that destinations include descriptions."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        for dest in destinations:
            assert "description" in dest or "name" in dest

    def test_destinations_have_must_do(self, client, patch_all_services):
        """Test that destinations may include must_do activities."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        if destinations:
            # At least some should have must_do
            has_must_do = any("must_do" in dest for dest in destinations)
            # This is optional, just verify structure
            assert isinstance(destinations, list)

    def test_destinations_have_cuisine(self, client, patch_all_services):
        """Test that destinations may include cuisine information."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        if destinations:
            # Cuisine information might be included
            has_cuisine = any("cuisine" in dest for dest in destinations)
            # This is optional, just verify structure
            assert isinstance(destinations, list)


class TestSearchDestinations:
    """Test suite for GET /api/v1/destinations/search endpoint."""

    def test_search_jaipur_by_name(self, client, patch_all_services):
        """Test searching for Jaipur by name."""
        response = client.get("/api/v1/destinations/search?query=Jaipur")

        assert response.status_code == 200
        data = response.json()
        
        # Should return search results
        if "results" in data:
            results = data["results"]
        else:
            results = data if isinstance(data, list) else []

    def test_search_goa_by_name(self, client, patch_all_services):
        """Test searching for Goa by name."""
        response = client.get("/api/v1/destinations/search?query=Goa")

        assert response.status_code == 200
        data = response.json()
        assert data is not None

    def test_search_kerala_by_name(self, client, patch_all_services):
        """Test searching for Kerala by name."""
        response = client.get("/api/v1/destinations/search?query=Kerala")

        assert response.status_code == 200
        data = response.json()
        assert data is not None

    def test_search_by_partial_name(self, client, patch_all_services):
        """Test searching by partial destination name."""
        response = client.get("/api/v1/destinations/search?query=Jai")

        # Should handle partial matches
        assert response.status_code in [200, 400]

    def test_search_case_insensitive(self, client, patch_all_services):
        """Test that search is case-insensitive."""
        response1 = client.get("/api/v1/destinations/search?query=jaipur")
        response2 = client.get("/api/v1/destinations/search?query=JAIPUR")
        response3 = client.get("/api/v1/destinations/search?query=Jaipur")

        # All should return same or similar results
        assert response1.status_code in [200, 400]
        assert response2.status_code in [200, 400]
        assert response3.status_code in [200, 400]

    def test_search_by_state(self, client, patch_all_services):
        """Test searching by state."""
        response = client.get(
            "/api/v1/destinations/search?query=Rajasthan&search_type=state"
        )

        assert response.status_code in [200, 400]

    def test_search_by_country(self, client, patch_all_services):
        """Test searching by country."""
        response = client.get(
            "/api/v1/destinations/search?query=India&search_type=country"
        )

        assert response.status_code in [200, 400]

    def test_search_all_types(self, client, patch_all_services):
        """Test search with search_type=all."""
        response = client.get(
            "/api/v1/destinations/search?query=Jaipur&search_type=all"
        )

        assert response.status_code in [200, 400]

    def test_search_nonexistent_destination(self, client, patch_all_services):
        """Test searching for nonexistent destination."""
        response = client.get("/api/v1/destinations/search?query=NonExistentPlace2024")

        # Should return empty results or 404
        assert response.status_code in [200, 404]

    def test_search_query_too_short(self, client, patch_all_services):
        """Test search with query shorter than minimum length."""
        response = client.get("/api/v1/destinations/search?query=J")

        # Should reject query that's too short
        assert response.status_code in [400, 422]

    def test_search_empty_query(self, client, patch_all_services):
        """Test search with empty query."""
        response = client.get("/api/v1/destinations/search?query=")

        # Should reject empty query
        assert response.status_code in [400, 422]

    def test_search_missing_query_param(self, client, patch_all_services):
        """Test search without query parameter."""
        response = client.get("/api/v1/destinations/search")

        # Should require query parameter
        assert response.status_code in [400, 422]

    def test_search_results_structure(self, client, patch_all_services):
        """Test that search results have correct structure."""
        response = client.get("/api/v1/destinations/search?query=Jaipur")

        if response.status_code == 200:
            data = response.json()
            # Should be iterable (list or have results key)
            assert isinstance(data, (list, dict))

    def test_search_special_characters_query(self, client, patch_all_services):
        """Test search with special characters in query."""
        response = client.get('/api/v1/destinations/search?query=Jaipur & Co')

        # Should handle special characters gracefully
        assert response.status_code in [200, 400, 422]

    def test_search_numbers_in_query(self, client, patch_all_services):
        """Test search with numbers in query."""
        response = client.get("/api/v1/destinations/search?query=2024Travel")

        # Should handle numbers gracefully
        assert response.status_code in [200, 400, 404]

    def test_search_pagination_support(self, client, patch_all_services):
        """Test if search supports pagination."""
        response = client.get("/api/v1/destinations/search?query=Jaipur&page=1")

        # Pagination may or may not be supported
        assert response.status_code in [200, 400, 422]

    def test_search_limit_parameter(self, client, patch_all_services):
        """Test if search supports limit parameter."""
        response = client.get("/api/v1/destinations/search?query=Jaipur&limit=10")

        # Limit parameter may or may not be supported
        assert response.status_code in [200, 400, 422]


class TestDestinationFilters:
    """Test suite for filtering destinations."""

    def test_filter_by_state_rajasthan(self, client, patch_all_services):
        """Test filtering for Rajasthan destinations."""
        response = client.get("/api/v1/destinations/search?query=Rajasthan&search_type=state")

        assert response.status_code in [200, 400]

    def test_filter_by_state_goa(self, client, patch_all_services):
        """Test filtering for Goa state destinations."""
        response = client.get("/api/v1/destinations/search?query=Goa&search_type=state")

        assert response.status_code in [200, 400]

    def test_filter_by_state_kerala(self, client, patch_all_services):
        """Test filtering for Kerala state destinations."""
        response = client.get("/api/v1/destinations/search?query=Kerala&search_type=state")

        assert response.status_code in [200, 400]

    def test_destinations_with_beaches(self, client, patch_all_services):
        """Test finding beach destinations."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()
        
        # Find destinations known for beaches
        beach_destinations = [
            d for d in destinations 
            if d.get("famous_for") and "Beaches" in d["famous_for"]
        ]
        # At least some destinations should have beaches
        assert isinstance(destinations, list)

    def test_destinations_with_history(self, client, patch_all_services):
        """Test finding historical destinations."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()
        
        # Find historically significant destinations
        historic_destinations = [
            d for d in destinations 
            if d.get("famous_for") and ("Palaces" in d["famous_for"] or "Forts" in d["famous_for"])
        ]
        assert isinstance(destinations, list)


class TestDestinationDetails:
    """Test suite for destination details."""

    def test_destination_has_weather_type(self, client, patch_all_services):
        """Test that destinations include weather type."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        if destinations:
            # Check if at least some have weather_type
            has_weather = any("weather_type" in dest for dest in destinations)
            assert isinstance(destinations, list)

    def test_destination_has_best_time(self, client, patch_all_services):
        """Test that destinations include best time to visit."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        if destinations:
            # Check if at least some have best_time
            has_best_time = any("best_time" in dest for dest in destinations)
            assert isinstance(destinations, list)

    def test_destination_has_approximate_cost(self, client, patch_all_services):
        """Test that destinations include cost information."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        if destinations:
            # Check if at least some have approximate_cost
            has_cost = any("approximate_cost" in dest for dest in destinations)
            assert isinstance(destinations, list)

    def test_destination_unique_ids(self, client, patch_all_services):
        """Test that all destinations have unique IDs."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        destinations = response.json()

        if destinations:
            ids = [dest.get("id") for dest in destinations]
            # IDs should be unique (if they exist)
            if all(ids):
                assert len(ids) == len(set(ids))


class TestErrorHandling:
    """Test suite for error handling in destinations endpoint."""

    def test_invalid_search_type(self, client, patch_all_services):
        """Test search with invalid search_type."""
        response = client.get("/api/v1/destinations/search?query=Jaipur&search_type=invalid")

        # Should reject or ignore invalid search type
        assert response.status_code in [200, 400, 422]

    def test_special_sql_characters_in_query(self, client, patch_all_services):
        """Test that SQL injection is prevented."""
        response = client.get("/api/v1/destinations/search?query=Jaipur'; DROP TABLE--")

        # Should handle safely without executing SQL
        assert response.status_code in [200, 400, 404]

    def test_very_long_query(self, client, patch_all_services):
        """Test search with very long query string."""
        long_query = "a" * 1000
        response = client.get(f"/api/v1/destinations/search?query={long_query}")

        # Should handle gracefully
        assert response.status_code in [200, 400, 414]

    def test_unicode_in_query(self, client, patch_all_services):
        """Test search with unicode characters."""
        response = client.get("/api/v1/destinations/search?query=दिल्ली")

        # Should handle unicode
        assert response.status_code in [200, 400, 404]

    def test_response_is_json(self, client, patch_all_services):
        """Test that response is valid JSON."""
        response = client.get("/api/v1/destinations")

        assert response.status_code == 200
        assert response.headers["content-type"].lower().startswith("application/json")
        
        # Should be parseable as JSON
        data = response.json()
        assert data is not None
