import factory
from factory.django import DjangoModelFactory
from django.contrib.auth import get_user_model
from accounts.models import Client
from meta_integration.models import MetaAdAccount, Campaign, AdSet, AdInsight
from landingpages.models import LandingPage, LandingPageLead, ClientBranding

User = get_user_model()


class ClientFactory(DjangoModelFactory):
    class Meta:
        model = Client
    
    name = factory.Faker('company')
    primary_color = '#1877f2'
    secondary_color = '#42a5f5'
    is_active = True


class UserFactory(DjangoModelFactory):
    class Meta:
        model = User
    
    username = factory.Faker('user_name')
    email = factory.Faker('email')
    first_name = factory.Faker('first_name')
    last_name = factory.Faker('last_name')
    role = 'PROPRIETARIO'
    is_active = True
    client = factory.SubFactory(ClientFactory)


class MasterUserFactory(UserFactory):
    role = 'MASTER'
    client = None
    is_master = True


class GestorUserFactory(UserFactory):
    role = 'GESTOR'


class MetaAccountFactory(DjangoModelFactory):
    class Meta:
        model = MetaAdAccount
    
    client = factory.SubFactory(ClientFactory)
    account_id = factory.Faker('random_number', digits=15)
    name = factory.Faker('company')
    currency = 'BRL'
    timezone_name = 'America/Sao_Paulo'
    access_token = factory.Faker('sha256')
    is_active = True


class CampaignFactory(DjangoModelFactory):
    class Meta:
        model = Campaign
    
    ad_account = factory.SubFactory(MetaAccountFactory)
    campaign_id = factory.Faker('random_number', digits=15)
    name = factory.Faker('catch_phrase')
    objective = 'CONVERSIONS'
    status = 'ACTIVE'
    daily_budget = factory.Faker('random_int', min=1000, max=10000)


class AdSetFactory(DjangoModelFactory):
    class Meta:
        model = AdSet
    
    campaign = factory.SubFactory(CampaignFactory)
    adset_id = factory.Faker('random_number', digits=15)
    name = factory.Faker('catch_phrase')
    status = 'ACTIVE'
    daily_budget = factory.Faker('random_int', min=500, max=5000)


class AdInsightFactory(DjangoModelFactory):
    class Meta:
        model = AdInsight
    
    ad_account = factory.SubFactory(MetaAccountFactory)
    campaign = factory.SubFactory(CampaignFactory)
    adset = factory.SubFactory(AdSetFactory)
    date = factory.Faker('date_this_month')
    impressions = factory.Faker('random_int', min=1000, max=100000)
    clicks = factory.Faker('random_int', min=10, max=1000)
    spend = factory.Faker('pydecimal', left_digits=4, right_digits=2, positive=True)
    conversions = factory.Faker('random_int', min=0, max=50)


class LandingPageFactory(DjangoModelFactory):
    class Meta:
        model = LandingPage
    
    client = factory.SubFactory(ClientFactory)
    name = factory.Faker('catch_phrase')
    slug = factory.Faker('slug')
    status = 'ACTIVE'
    access_type = 'PUBLIC'
    html_file = factory.django.FileField(filename='test.html')
    views_count = factory.Faker('random_int', min=0, max=10000)
    conversions_count = factory.Faker('random_int', min=0, max=100)


class LandingPageLeadFactory(DjangoModelFactory):
    class Meta:
        model = LandingPageLead
    
    landing_page = factory.SubFactory(LandingPageFactory)
    name = factory.Faker('name')
    email = factory.Faker('email')
    phone = factory.Faker('phone_number')
    message = factory.Faker('text', max_nb_chars=200)
    ip_address = factory.Faker('ipv4')
    user_agent = factory.Faker('user_agent')
    utm_source = factory.Faker('word')
    utm_medium = factory.Faker('word')
    utm_campaign = factory.Faker('word')


class ClientBrandingFactory(DjangoModelFactory):
    class Meta:
        model = ClientBranding
    
    client = factory.SubFactory(ClientFactory)
    primary_color = '#1877f2'
    secondary_color = '#42a5f5'
    accent_color = '#4caf50'
    meta_title = factory.Faker('sentence', nb_words=4)
    meta_description = factory.Faker('text', max_nb_chars=150)
