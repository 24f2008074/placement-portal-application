from flask_restful import Resource
from flask import request, jsonify, make_response
from flask_security import utils, current_user, auth_token_required

from controllers.user_datastore import user_datastore
from controllers.database import db

class LoginAPI(Resource):
    def post(self):

        login_credentials = request.get_json()

        if not login_credentials or not login_credentials.get('email') or not login_credentials.get('password'):
            result = {
                'message': 'Login Credentials Missing',
            }
            return make_response(jsonify(result), 400)
        
        user = user_datastore.find_user(email=login_credentials.get('email'))

        if not user:    
            result = {
                'message': 'User Not Found',
            }
            return make_response(jsonify(result), 404)
        # Allow only students, companies or admins to login via this API
        allowed_roles = {'student', 'company', 'admin'}
        user_roles = {r.name for r in user.roles}
        if not (user_roles & allowed_roles):
            result = {
                'message': 'Unauthorized role for login',
            }
            return make_response(jsonify(result), 403)
        
        if not utils.verify_password(login_credentials['password'], user.password):
            result = {
                'message': 'Invalid Password',
            }
            return make_response(jsonify(result), 401)
        if user.has_role('student') and user.student_profile and user.student_profile.is_blacklisted:
            return make_response(jsonify({'message': 'Your account has been blacklisted by the administration. You cannot log in.'}), 403)
            
        # 2. Check if it's a company and they are blacklisted
        if user.has_role('company') and user.company_profile and user.company_profile.approval_status == 'blacklisted':
            return make_response(jsonify({'message': 'Your company account has been blacklisted. Contact the placement cell.'}), 403)
        # ------------------------------------
        auth_token = user.get_auth_token()
        utils.login_user(user)
        user_role = user.roles[0].name if user.roles else 'student'
        
        response = {
            'message': 'Login Successful',
            'token': auth_token,  # Moved to top level so frontend finds data.token
            'role': user_role,    # Moved to top level so frontend finds data.role
            
            # You can keep user_details here if you want to use id/email later in the frontend!
            'user_details': {
                'id': user.id,
                'email': user.email
            }
        }

        return make_response(jsonify(response), 200)


class LogoutAPI(Resource):
    @auth_token_required
    
    def post(self):
        utils.logout_user()
        response = {
            'message': 'Logout Successful'
        }

        return make_response(jsonify(response), 200)
    
class RegisterAPI(Resource):
    def post(self):
        creds = request.get_json()

        if not creds or 'email' not in creds or 'password' not in creds:
            result = {
                'message': 'Registration Credentials Missing',
            }
            return make_response(jsonify(result), 400)

        role_name = creds.get('role')
        
        if role_name not in ['student', 'company']:
            result = {
                'message': 'Invalid Role',
            }
            return make_response(jsonify(result), 400)

        if user_datastore.find_user(email = creds['email']):
            result = {
                'message': 'User Already Exists',
            }
            return make_response(jsonify(result), 409)
        
        role = user_datastore.find_role(role_name)
        user_datastore.create_user(
            email = creds['email'],
            password = creds['password'],
            roles = [role]
        )

        db.session.commit()
        response = {
            'message': 'Registration Successful',
            'user_details': {
                'email': creds['email'],
                'roles': [role.name]
            }
        }

        return make_response(jsonify(response), 201)