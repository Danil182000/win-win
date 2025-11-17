from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from app.database import models

class UserCRUD:
    @staticmethod
    def get_user_by_telegram_id(db: Session, telegram_id: int):
        return db.query(models.User).filter(models.User.telegram_id == telegram_id).first()
    
    @staticmethod
    def get_user_by_ref_code(db: Session, ref_code: str):
        return db.query(models.User).filter(models.User.ref_code == ref_code).first()
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int):
        return db.query(models.User).filter(models.User.id == user_id).first()
    
    @staticmethod
    def create_user(db: Session, telegram_id: int, username: str, display_name: str, ref_code: str = None):
        db_user = models.User(
            telegram_id=telegram_id,
            username=username,
            display_name=display_name,
            ref_code=ref_code
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def update_balance(db: Session, user_id: int, amount: float):
        user = db.query(models.User).filter(models.User.id == user_id).first()
        if user:
            user.balance = float(user.balance or 0) + amount
            db.commit()
            db.refresh(user)
        return user

class TaskCRUD:
    @staticmethod
    def get_active_tasks(db: Session):
        return db.query(models.Task).filter(models.Task.active == True).all()
    
    @staticmethod
    def get_task_by_id(db: Session, task_id: int):
        return db.query(models.Task).filter(models.Task.id == task_id).first()

class TaskAttemptCRUD:
    @staticmethod
    def create_task_attempt(db: Session, user_id: int, task_id: int, status: str = "pending", reward_given: bool = False):
        attempt = models.TaskAttempt(
            user_id=user_id,
            task_id=task_id,
            status=status,
            reward_given=reward_given
        )
        db.add(attempt)
        db.commit()
        db.refresh(attempt)
        return attempt
    
    @staticmethod
    def get_user_task_attempt(db: Session, user_id: int, task_id: int):
        return db.query(models.TaskAttempt).filter(
            and_(
                models.TaskAttempt.user_id == user_id,
                models.TaskAttempt.task_id == task_id
            )
        ).first()
    
    @staticmethod
    def get_completed_tasks_count(db: Session, user_id: int):
        return db.query(models.TaskAttempt).filter(
            and_(
                models.TaskAttempt.user_id == user_id,
                models.TaskAttempt.status == "approved"
            )
        ).count()

class ReferralCRUD:
    @staticmethod
    def create_referral(db: Session, referrer_id: int, referred_user_id: int):
        referral = models.Referral(
            referrer_id=referrer_id,
            referred_user_id=referred_user_id
        )
        db.add(referral)
        db.commit()
        db.refresh(referral)
        return referral
    
    @staticmethod
    def get_referral_by_referred(db: Session, referred_user_id: int):
        return db.query(models.Referral).filter(
            models.Referral.referred_user_id == referred_user_id
        ).first()
    
    @staticmethod
    def get_referral_stats(db: Session, user_id: int):
        total_referrals = db.query(models.Referral).filter(
            models.Referral.referrer_id == user_id
        ).count()
        
        rewarded_referrals = db.query(models.Referral).filter(
            and_(
                models.Referral.referrer_id == user_id,
                models.Referral.reward_granted == True
            )
        ).count()
        
        return total_referrals, rewarded_referrals

class TransactionCRUD:
    @staticmethod
    def create_transaction(db: Session, user_id: int, type: str, amount: float, details: str = None):
        transaction = models.Transaction(
            user_id=user_id,
            type=type,
            amount=amount,
            details=details
        )
        db.add(transaction)
        db.commit()
        db.refresh(transaction)
        return transaction

class WithdrawCRUD:
    @staticmethod
    def create_withdraw_request(db: Session, user_id: int, amount: float, method: str, details: str = None):
        request = models.WithdrawRequest(
            user_id=user_id,
            amount=amount,
            method=method,
            details=details
        )
        db.add(request)
        db.commit()
        db.refresh(request)
        return request
    
    @staticmethod
    def get_pending_requests(db: Session):
        return db.query(models.WithdrawRequest).filter(
            models.WithdrawRequest.status == "pending"
        ).all()