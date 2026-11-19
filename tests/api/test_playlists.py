from uuid import uuid4

import pytest


pytestmark = [pytest.mark.api, pytest.mark.mutating]


def test_playlist_lifecycle(api, song_ids):
    name = f"sdet-{uuid4().hex}"
    renamed = f"{name}-renamed"
    playlist_id = None

    try:
        created = api.request(
            "POST",
            "/api/playlist",
            json={"name": name, "rules": []},
        )
        assert created.status_code == 200
        playlist_id = created.json()["id"]
        assert created.json()["name"] == name

        synced = api.request(
            "PUT",
            f"/api/playlist/{playlist_id}/sync",
            json={"songs": song_ids},
        )
        assert synced.status_code == 200

        songs = api.request(
            "GET",
            f"/api/playlist/{playlist_id}/songs",
        )
        assert songs.status_code == 200
        assert songs.json() == song_ids

        updated = api.request(
            "PUT",
            f"/api/playlist/{playlist_id}",
            json={"name": renamed},
        )
        assert updated.status_code == 200
        assert updated.json()["name"] == renamed

        listed = api.request("GET", "/api/playlist")
        assert listed.status_code == 200
        assert any(
            row["id"] == playlist_id and row["name"] == renamed
            for row in listed.json()
        )

    finally:
        if playlist_id is not None:
            deleted = api.request(
                "DELETE",
                f"/api/playlist/{playlist_id}",
            )
            assert deleted.status_code == 200, (
                f"Cleanup failed for test playlist {playlist_id}"
            )

            listed = api.request("GET", "/api/playlist")
            assert listed.status_code == 200
            assert all(
                row["id"] != playlist_id
                for row in listed.json()
            )
