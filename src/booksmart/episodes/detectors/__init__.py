"""One module per pattern. Each subclasses EpisodeDetector and owns its own
phase names, entry conditions and priors; the base class owns the ordering, the
stamps and the terminal verdict, which every pattern needs identically."""
