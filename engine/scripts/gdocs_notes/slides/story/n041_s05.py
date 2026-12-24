#!/usr/bin/env python3
"""Story animation for note 0.4.1, section 5: Concept Buildup: From Zero to Scale. Rule 125."""
from story_kit import *  # noqa: F401,F403


def build(d):
    d.stack("Grow from one server", [("One server","far users are slow",1,"Everyone visits one place."),("CDN for static","images and scripts",2,"Copies move near users."),("Cache rules","versioned names",3,"Releases now show correctly."),("Filtering","rate limits",4,"A sale brings a hostile flood."),("Hidden origin","no way around",5,"Attackers cannot skip the edge.")])
    d.end("The edge grows up", ["First it is a cache","Then it becomes a shield","Each stage removes a weakness"], "Add each layer when the pain appears.")


run(build)
