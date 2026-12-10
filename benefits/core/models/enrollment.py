import logging
import uuid

from cdt_identity.models import ClaimsVerificationRequest, IdentityGatewayConfig
from django.db import models
from django.utils import timezone
from multiselectfield import MultiSelectField

from .common import PemData, SecretNameField

logger = logging.getLogger(__name__)


class EnrollmentMethods:
    SELF_SERVICE = "self_service"
    IN_PERSON = "in_person"


SUPPORTED_METHODS = (
    (EnrollmentMethods.SELF_SERVICE, EnrollmentMethods.SELF_SERVICE.replace("_", "-").capitalize()),
    (EnrollmentMethods.IN_PERSON, EnrollmentMethods.IN_PERSON.replace("_", "-").capitalize()),
)


class SystemName(models.TextChoices):
    CALFRESH = "calfresh"
    COURTESY_CARD = "courtesy_card"
    GCTD_CARD = "gctd_card"
    MEDICARE = "medicare"
    METRO_MOBILITY_WALLET = "metro_mobility_wallet"
    OLDER_ADULT = "senior"
    REDUCED_FARE_MOBILITY_ID = "mobility_pass"
    SCMETRO_CARD = "scmetro_card"
    VETERAN = "veteran"


class EligibilityApiVerificationRequest(models.Model):
    """Represents configuration for eligibility verification via Eligibility API calls."""

    id = models.AutoField(primary_key=True)
    label = models.SlugField(
        help_text="A human readable label, used as the display text in Admin.",
    )
    api_url = models.URLField(help_text="Fully qualified URL for an Eligibility API server.")
    api_auth_header = models.CharField(
        help_text="The auth header to send in Eligibility API requests.",
        max_length=50,
    )
    api_auth_key_secret_name = SecretNameField(
        help_text="The name of a secret containing the value of the auth header to send in Eligibility API requests.",
    )
    client_private_key = models.ForeignKey(
        PemData,
        related_name="+",
        on_delete=models.PROTECT,
        default=None,
        null=True,
        help_text="Private key used to sign Eligibility API tokens created on behalf of the Benefits client.",
    )
    client_public_key = models.ForeignKey(
        PemData,
        related_name="+",
        on_delete=models.PROTECT,
        default=None,
        null=True,
        help_text="Public key corresponding to the Benefits client's private key, used by Eligibility Verification servers to encrypt responses.",  # noqa: E501
    )
    api_public_key = models.ForeignKey(
        PemData,
        related_name="+",
        on_delete=models.PROTECT,
        help_text="The public key used to encrypt Eligibility API requests and to verify signed Eligibility API responses.",
    )
    api_jwe_cek_enc = models.CharField(
        help_text="The JWE-compatible Content Encryption Key (CEK) key-length and mode to use in Eligibility API requests.",
        max_length=50,
    )
    api_jwe_encryption_alg = models.CharField(
        help_text="The JWE-compatible encryption algorithm to use in Eligibility API requests.",
        max_length=50,
    )
    api_jws_signing_alg = models.CharField(
        help_text="The JWS-compatible signing algorithm to use in Eligibility API requests.",
        max_length=50,
    )

    def __str__(self):
        return self.label

    @property
    def api_auth_key(self):
        """The Eligibility API auth key as a string."""
        secret_field = self._meta.get_field("api_auth_key_secret_name")
        return secret_field.secret_value(self)

    @property
    def client_private_key_data(self):
        """The private key used to sign Eligibility API tokens created by the Benefits client as a string."""
        return self.client_private_key.data

    @property
    def client_public_key_data(self):
        """The public key corresponding to the Benefits client's private key as a string."""
        return self.client_public_key.data

    @property
    def api_public_key_data(self):
        """The Eligibility API public key as a string."""
        return self.api_public_key.data


class EnrollmentFlow(models.Model):
    """Represents a user journey through the Benefits app for a single eligibility type."""

    id = models.AutoField(primary_key=True)
    system_name = models.SlugField(
        choices=SystemName,
        help_text="Primary internal system name for this EnrollmentFlow instance, e.g. in analytics and Eligibility API requests.",  # noqa: 501
    )
    label = models.CharField(
        blank=True,
        default="",
        help_text="A human readable label, shown to users on the front end.",
    )
    supported_enrollment_methods = MultiSelectField(
        choices=SUPPORTED_METHODS,
        max_choices=2,
        max_length=50,
        default=[EnrollmentMethods.SELF_SERVICE, EnrollmentMethods.IN_PERSON],
        help_text="If the flow is supported by self-service enrollment, in-person enrollment, or both",
    )
    in_person_policy = models.TextField(
        default="",
        blank=True,
        help_text="The policy language used by transit agency staff to verify a user's eligibility in-person.",
    )
    sign_out_button_template = models.CharField(default="", blank=True, help_text="Template that renders sign-out button")
    sign_out_link_template = models.CharField(default="", blank=True, help_text="Template that renders sign-out link")
    oauth_config = models.ForeignKey(
        IdentityGatewayConfig,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        help_text="The IdG connection details for this flow.",
    )
    claims_request = models.ForeignKey(
        ClaimsVerificationRequest,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        help_text="The claims request details for this flow.",
    )
    api_request = models.ForeignKey(
        EligibilityApiVerificationRequest,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        help_text="The Eligibility API request details for this flow.",
    )
    supports_expiration = models.BooleanField(
        default=False,
        verbose_name="Supports automatically calculated expiration",
        help_text="Indicates if the enrollment expires on an automatically calculated timeframe. If selected, the two fields below must also be populated. Applies to both self-service and in-person (when “Supports manually entered expiration” is not checked below) enrollments.",  # noqa: 501
    )
    expiration_days = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="If the flow supports calculated expiration dates, how many days should the enrollment last before it expires?",  # noqa: 501
    )
    expiration_reenrollment_days = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text="If the enrollment supports calculated expiration, number of days preceding the expiration date during which a user can re-enroll.",  # noqa: E501
    )
    supports_custom_expiration = models.BooleanField(
        default="False",
        verbose_name="Supports manually entered expiration",
        help_text="Indicates that a staff user must enter an expiration date during the in-person enrollment process. Ignored for self-service enrollments.",  # noqa: 501
    )
    display_order = models.PositiveSmallIntegerField(default=0, blank=False, null=False)

    class Meta:
        ordering = ["display_order"]

    def __str__(self):
        return self.label

    @property
    def eligibility_api_auth_key(self):
        if self.uses_api_verification:
            return self.api_request.api_auth_key
        else:
            return None

    @property
    def eligibility_api_public_key_data(self):
        """This flow's Eligibility API public key as a string."""
        if self.uses_api_verification:
            return self.api_request.api_public_key_data
        else:
            return None

    @property
    def selection_label_template(self):
        return self.get_selection_label_template(self.system_name)

    @property
    def uses_claims_verification(self):
        """True if this flow verifies via the Identity Gateway and has a scope and claim. False otherwise."""
        return (
            self.oauth_config is not None and bool(self.claims_request.scopes) and bool(self.claims_request.eligibility_claim)
        )

    @property
    def uses_api_verification(self):
        """True if this flow verifies via the Eligibility API. False otherwise."""
        return self.api_request is not None

    @property
    def claims_scheme(self):
        if self.uses_claims_verification:
            return self.claims_request.scheme or self.oauth_config.scheme
        else:
            return None

    @property
    def eligibility_verifier(self):
        """A str representing the entity that verifies eligibility for this flow.

        Either the client name of the flow's claims provider, or the URL to the eligibility API.
        """
        if self.uses_claims_verification:
            return self.oauth_config.client_name
        elif self.uses_api_verification:
            return self.api_request.api_url
        else:
            return "undefined"

    @property
    def supports_sign_out(self):
        return bool(self.sign_out_button_template) or bool(self.sign_out_link_template)

    @property
    def apply_badge_prefix(self):
        if self.system_name in [SystemName.COURTESY_CARD, SystemName.REDUCED_FARE_MOBILITY_ID]:
            return True
        else:
            return False

    @staticmethod
    def by_id(id):
        """Get an EnrollmentFlow instance by its ID."""
        logger.debug(f"Get {EnrollmentFlow.__name__} by id: {id}")
        return EnrollmentFlow.objects.get(id=id)

    @staticmethod
    def get_selection_label_template(system_name):
        return f"eligibility/includes/selection-label--{system_name}.html"


class EnrollmentGroup(models.Model):
    id = models.AutoField(primary_key=True)
    transit_agency = models.ForeignKey(
        "core.TransitAgency",
        on_delete=models.PROTECT,
        help_text="The transit agency that this group is for.",
    )
    enrollment_flow = models.ForeignKey(
        EnrollmentFlow,
        on_delete=models.PROTECT,
        help_text="The enrollment flow that this group is for.",
    )

    def __str__(self):
        return f"{self.enrollment_flow} ({self.transit_agency.slug})"


class EnrollmentEvent(models.Model):
    """A record of a successful enrollment."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    transit_agency = models.ForeignKey("core.TransitAgency", on_delete=models.PROTECT)
    enrollment_flow = models.ForeignKey(EnrollmentFlow, on_delete=models.PROTECT)
    enrollment_method = models.CharField(
        choices={
            EnrollmentMethods.SELF_SERVICE: EnrollmentMethods.SELF_SERVICE,
            EnrollmentMethods.IN_PERSON: EnrollmentMethods.IN_PERSON,
        }
    )
    verified_by = models.CharField()
    enrollment_datetime = models.DateTimeField(default=timezone.now)
    expiration_datetime = models.DateTimeField(blank=True, null=True)
    extra_claims = models.CharField(blank=True, default="")

    def __str__(self):
        dt = timezone.localtime(self.enrollment_datetime)
        ts = dt.strftime("%b %d, %Y, %I:%M %p")
        return f"{ts}, {self.transit_agency}, {self.enrollment_flow}"
