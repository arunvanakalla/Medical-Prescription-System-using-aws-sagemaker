"""
SMS OTP service for phone number verification
"""

import random
import string
import json
import os
from datetime import datetime, timedelta

class SMSService:
    def __init__(self):
        self.otp_storage_file = 'data/sms_otp_storage.json'
        self.otp_storage = {}
        self.load_otp_storage()
        
    def load_otp_storage(self):
        """Load OTP storage from file."""
        if os.path.exists(self.otp_storage_file):
            try:
                with open(self.otp_storage_file, 'r') as f:
                    self.otp_storage = json.load(f)
            except Exception as e:
                print(f"Error loading SMS OTP storage: {e}")
                self.otp_storage = {}
        else:
            os.makedirs(os.path.dirname(self.otp_storage_file), exist_ok=True)
    
    def save_otp_storage(self):
        """Save OTP storage to file."""
        with open(self.otp_storage_file, 'w') as f:
            json.dump(self.otp_storage, f, indent=2)
    
    def generate_otp(self, length=6):
        """Generate a random OTP."""
        return ''.join(random.choices(string.digits, k=length))
    
    def validate_phone_number(self, phone):
        """Validate phone number format for Indian numbers."""
        # Remove all non-digit characters
        phone_digits = ''.join(filter(str.isdigit, phone))
        
        # Handle Indian phone numbers
        if phone_digits.startswith('91'):
            # Remove country code if present
            if len(phone_digits) == 12:
                phone_digits = phone_digits[2:]
            elif len(phone_digits) == 13:
                phone_digits = phone_digits[2:]
        
        # Check if it's a valid Indian mobile number (10 digits starting with 6,7,8,9)
        if len(phone_digits) == 10:
            if phone_digits[0] in ['6', '7', '8', '9']:
                return True, phone_digits
            else:
                return False, "Indian mobile number must start with 6, 7, 8, or 9"
        elif len(phone_digits) == 11 and phone_digits[0] == '0':
            # Handle numbers starting with 0
            if phone_digits[1] in ['6', '7', '8', '9']:
                return True, phone_digits[1:]  # Remove leading 0
            else:
                return False, "Invalid Indian mobile number format"
        else:
            return False, "Indian mobile number must be 10 digits"
        
        return True, phone_digits
    
    def send_otp_sms(self, phone_number, username):
        """Simulate sending OTP via SMS (for demo purposes)."""
        try:
            # Validate phone number
            is_valid, clean_phone = self.validate_phone_number(phone_number)
            if not is_valid:
                return False, clean_phone
            
            # Generate OTP
            otp = self.generate_otp()
            expiry_time = datetime.now() + timedelta(minutes=5)  # SMS OTP expires in 5 minutes
            
            # Store OTP
            self.otp_storage[clean_phone] = {
                'otp': otp,
                'username': username,
                'expiry': expiry_time.isoformat(),
                'verified': False,
                'original_phone': phone_number
            }
            self.save_otp_storage()
            
            # Print OTP to console for demo - NO UNICODE
            print("\n" + "="*60)
            print("SMS OTP VERIFICATION")
            print("="*60)
            print(f"To: {phone_number}")
            print(f"Username: {username}")
            print(f"OTP Code: {otp}")
            print(f"Expires: {expiry_time.strftime('%Y-%m-%d %H:%M:%S')}")
            print("="*60)
            print("Note: In production, this would be sent via SMS")
            print("="*60 + "\n")
            
            return True, "OTP sent successfully via SMS (check console for demo)"
            
        except Exception as e:
            print(f"Error in SMS service: {e}")
            return False, f"Failed to send SMS: {str(e)}"
    
    def verify_otp(self, phone_number, otp):
        """Verify OTP for phone number."""
        # Clean phone number for lookup
        is_valid, clean_phone = self.validate_phone_number(phone_number)
        if not is_valid:
            return False, "Invalid phone number format"
        
        if clean_phone not in self.otp_storage:
            return False, "No OTP found for this phone number"
        
        stored_data = self.otp_storage[clean_phone]
        stored_otp = stored_data['otp']
        expiry_time = datetime.fromisoformat(stored_data['expiry'])
        
        # Check if OTP is expired
        if datetime.now() > expiry_time:
            del self.otp_storage[clean_phone]
            self.save_otp_storage()
            return False, "OTP has expired. Please request a new one."
        
        # Check if OTP matches
        if stored_otp == otp:
            stored_data['verified'] = True
            self.save_otp_storage()
            return True, "Phone number verified successfully"
        else:
            return False, "Invalid OTP"
    
    def is_phone_verified(self, phone_number):
        """Check if phone number is verified."""
        is_valid, clean_phone = self.validate_phone_number(phone_number)
        if not is_valid:
            return False
        
        if clean_phone in self.otp_storage:
            return self.otp_storage[clean_phone].get('verified', False)
        return False
    
    def cleanup_expired_otps(self):
        """Remove expired OTPs."""
        current_time = datetime.now()
        expired_phones = []
        
        for phone, data in self.otp_storage.items():
            expiry_time = datetime.fromisoformat(data['expiry'])
            if current_time > expiry_time:
                expired_phones.append(phone)
        
        for phone in expired_phones:
            del self.otp_storage[phone]
        
        if expired_phones:
            self.save_otp_storage()
            print(f"Cleaned up {len(expired_phones)} expired SMS OTPs")
    
    def get_phone_display(self, phone_number):
        """Format phone number for display (Indian format)."""
        is_valid, clean_phone = self.validate_phone_number(phone_number)
        if not is_valid:
            return phone_number
        
        # Format as +91 XXXXX XXXXX for Indian numbers
        if len(clean_phone) == 10:
            return f"+91 {clean_phone[:5]} {clean_phone[5:]}"
        else:
            return f"+91 {clean_phone}"
