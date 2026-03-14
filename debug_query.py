from models import User

try:
    print('Running query...')
    print(User.query.all())
except Exception as e:
    print('ERROR:', type(e), e)
