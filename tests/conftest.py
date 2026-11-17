from hypothesis import settings

settings.register_profile("reproducible", max_examples=300, derandomize=True, database=None, deadline=None)
settings.load_profile("reproducible")
