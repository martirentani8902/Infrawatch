def validate_type(value: object,
                  expected_type: type,
                  parameter_name: str
                  ) -> None:
    if not isinstance(value, expected_type):
        raise TypeError(
            f"'{parameter_name}' must be an instance of"
            f"{expected_type.__name__}, "
            f"got {type(value).__name__} instead"
        )
    