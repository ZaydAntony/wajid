from rest_framework.renderers import BrowsableAPIRenderer


class BusinessBrowsableAPIRenderer(BrowsableAPIRenderer):
    """Browsable API with a "Get location" button on the register form.

    The button uses the browser's own location (no address lookup), fills in
    latitude and longitude, and keeps those two fields hidden so nobody has to
    type them.
    """

    template = "businesses/api_with_location.html"
