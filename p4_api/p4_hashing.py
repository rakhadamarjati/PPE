from passlib.context import CryptContext

password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class Hash:
    @staticmethod
    def create_pw_hash(pw: str):
        """
        Returns hash of the password.

        Args:
            pw (str): Password string to hash.
        
        Returns:
            str: Password hash string.
        """
        return password_context.hash(pw)
    
    @staticmethod
    def verify_pw(regular_pw: str, hashed_pw: str):
        """
        Verifies the password against its existing hash.

        Args:
            regular_pw (str): Password to verify.
            hashed_pw (str): Existing hash of the password.
        
        Returns:
            bool: True if the password is verified, False otherwise.
        """
        return password_context.verify(regular_pw, hashed_pw)