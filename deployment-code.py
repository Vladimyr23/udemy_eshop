# AWS deployment code (instructions: 
# https://rathank.com/deploy-django-greatkart-project-on-amazon-aws-elastic-beanstalk/,
# https://docs.aws.amazon.com/elasticbeanstalk/latest/dg/create-deploy-python-django.html)

# For AWS deployment create folder '.ebextensions' in the root project folder
# In the .ebextensions directory, add a configuration file named django.config with the following text.
option_settings:
  aws:elasticbeanstalk:container:python:
    WSGIPath: greatkart.wsgi:application # path to your Django WSGI application, change name to your project name
  aws:elasticbeanstalk:environment:proxy:staticfiles:
    /static: static

# Database Configuration
# This code block goes into the settings.py to connect the app to the RDS (Postgresql) Amazon database
import os
from decouple import config

if 'RDS_DB_NAME' in os.environ:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': os.environ['RDS_DB_NAME'],
            'USER': os.environ['RDS_USERNAME'],
            'PASSWORD': os.environ['RDS_PASSWORD'],
            'HOST': os.environ['RDS_HOSTNAME'],
            'PORT': os.environ['RDS_PORT'],
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }



# Container Commands
# This code block goes into the Dockerfile (.ebextensions\db-migrate.config) 
# to make migrations and create superuser, database tables on AWS server, 
# change name, password to your project superuser name
# after deployment is successful delete the part of the code block where superuser is created
container_commands:
  01_migrate:
    command: "source /var/app/venv/*/bin/activate && python3 manage.py migrate"
    leader_only: true
  02_createsuperuser:
    command: "source /var/app/venv/*/bin/activate && echo from accounts.models import Account; Account.objects.create_superuser('first_name', 'last_name', 'your-email@gmail.com', 'yourusername', 'password') | python manage.py shell"
    leader_only: true
option_settings:
  aws:elasticbeanstalk:application:environment:
    DJANGO_SETTINGS_MODULE: greatkart.settings




# AWS S3 Static Files Configuration
# This code block goes into the settings.py to connect the app to the AWS S3 bucket storage
AWS_ACCESS_KEY_ID = config('AWS_ACCESS_KEY_ID')
AWS_SECRET_ACCESS_KEY = config('AWS_SECRET_ACCESS_KEY')
AWS_STORAGE_BUCKET_NAME = config('AWS_STORAGE_BUCKET_NAME')
AWS_S3_CUSTOM_DOMAIN = '%s.s3.amazonaws.com' % AWS_STORAGE_BUCKET_NAME
AWS_S3_OBJECT_PARAMETERS = {
    'CacheControl': 'max-age=86400',
}
AWS_S3_FILE_OVERWRITE = False
AWS_DEFAULT_ACL = 'public-read'
AWS_LOCATION = 'static'

STATICFILES_DIRS = [
    'greatkart/static',
]
STATIC_URL = 'https://%s/%s/' % (AWS_S3_CUSTOM_DOMAIN, AWS_LOCATION)
STATICFILES_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'



# AWS S3 Media Files Configuration
from storages.backends.s3boto3 import S3Boto3Storage
class MediaStorage(S3Boto3Storage):
    location = 'media'
    file_overwrite = False