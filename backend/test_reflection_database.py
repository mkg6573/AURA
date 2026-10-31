def test_reflection_database(test_db):

    from backend.models.reflection import ReflectionRecord

    reflection = ReflectionRecord(
        user_id=999,
        summary="User completes short tasks consistently.",
        strengths="Consistent task completion.",
        weaknesses="Struggles with complex tasks.",
        recommendation="Break complex tasks into smaller steps."
    )

    test_db.add(reflection)
    test_db.commit()

    saved_reflection = test_db.query(
        ReflectionRecord
    ).filter(
        ReflectionRecord.user_id == 999
    ).first()

    assert saved_reflection is not None
    assert saved_reflection.summary == (
        "User completes short tasks consistently."
    )

    print("Reflection database test passed!")