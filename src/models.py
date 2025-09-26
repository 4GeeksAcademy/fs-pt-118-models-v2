from flask_sqlalchemy import SQLAlchemy
import enum
from sqlalchemy import String, Boolean, Text, ForeignKey, Float, Date, DateTime, Enum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime, date


db = SQLAlchemy()


class RoleEnum(enum.Enum):
    ADMIN = 'admin'
    USER = 'user'
    GUEST = 'guest'


class User(db.Model):
    __tablename__ = 'user'
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean(), nullable=False)
    balance: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)
    role: Mapped[RoleEnum] = mapped_column(
        Enum(RoleEnum, name="role_enum", create_type=True),
        default=RoleEnum.USER
    )
    colection: Mapped[dict] = mapped_column(JSON, default={})
    profile: Mapped["Profile"] = relationship(
        back_populates='user', uselist=False)
    post: Mapped[list["Post"]] = relationship(
        back_populates='user', uselist=True)

    comments: Mapped[list["Comment"]] = relationship(
        back_populates='user', uselist=True)
    groups: Mapped[list["UserGroups"]] = relationship(
        back_populates="user", uselist=True)

    followers: Mapped[list["Followers"]] = relationship(
        back_populates="followed",
        foreign_keys="Followers.followed_id"
    )

    following: Mapped[list["Followers"]] = relationship(
        back_populates="follower",
        foreign_keys="Followers.follower_id"
    )

    def serialize(self):
        return {
            "id": self.id,
            "email": self.email,
            "is_active": self.is_active,
            "balance": self.balance,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "role": self.role.value if self.role else None,
            "colection": self.colection,
            "profile": self.serialize(),
            "comments": [c.serialize() for c in self.comments] if self.comments else [],
            "groups": [g.serialize() for g in self.groups] if self.groups else [],
            "follwers": [{
                "id": self.follower.id,
                "email": self.follower.email
            } for f in self.follwers] if self.follower else None,
            "follwing": [{
                "id": self.following.id,
                "email": self.following.email
            } for f in self.follwers] if self.following else None,
        }




class Followers(db.Model):
    __tablename__ = 'followers'
    id: Mapped[int] = mapped_column(primary_key=True)
    follower_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    followed_id: Mapped[int] = mapped_column(ForeignKey('user.id'))

    follower: Mapped["User"] = relationship(
        back_populates="following", foreign_keys=[follower_id])
    followed: Mapped["User"] = relationship(
        back_populates="followers", foreign_keys=[followed_id])

    def serialize(self):
        return {
            "id": self.id,
            "follower": {
                "id": self.follower.id,
                "email": self.follower.email
            } if self.follower else None,
            "following": {
                "id": self.following.id,
                "email": self.following.email
            } if self.following else None,
        }


class Profile(db.Model):
    __tablename__ = 'profile'
    id: Mapped[int] = mapped_column(primary_key=True)
    bio: Mapped[str] = mapped_column(Text(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    user: Mapped["User"] = relationship(
        back_populates='profile', uselist=False)

    def serialize(self):
        return {
            "id": self.id,
            "bio": self.bio,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "user": {
                "id": self.user.id,
                "email": self.user.email
            }

        }


class Post(db.Model):
    __tablename__ = 'post'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    content: Mapped[str] = mapped_column(Text(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    user: Mapped["User"] = relationship(back_populates='post', uselist=False)
    comments: Mapped[list["Comment"]] = relationship(
        back_populates='post', uselist=True)

    def serialize(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,

            "user": {
                "id": self.user.id,
                "email": self.user.email
            } if self.user else None,
            "comments": [c.serialize() for c in self.comments] if self.comments else []
        }


class Comment(db.Model):
    __tablename__ = 'comment'
    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(Text(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)

    post_id: Mapped[int] = mapped_column(ForeignKey('post.id'))
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))

    post: Mapped["Post"] = relationship(
        back_populates='comments', uselist=False)
    user: Mapped["User"] = relationship(
        back_populates='comments', uselist=False)

    def serialize(self):
        return {
            "id": self.id,
            "content": self.content,
            "created_at": self.created_at.isoformat() if self.created_at else None,

            "post": {
                "id": self.post.id,
                "title": self.post.title
            }
        }


class Group(db.Model):
    __tablename__ = 'group'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    content: Mapped[str] = mapped_column(Text(), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)
    members: Mapped[list["UserGroups"]] = relationship(
        back_populates="group", uselist=True)

    def serialize(self):
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None,

            "content": self.content,
            "members": [m.serialize() for m in self.members] if self.members else None
        }


class UserGroups(db.Model):
    __tablename__ = 'user_groups'
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow)

    user_id: Mapped[int] = mapped_column(ForeignKey('user.id'))
    group_id: Mapped[int] = mapped_column(ForeignKey('group.id'))
    user: Mapped["User"] = relationship(back_populates="groups")
    group: Mapped["Group"] = relationship(back_populates="members")

    def serialize(self):
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "user": {
                "id": self.user.id,
                "email": self.user.email
            } if self.user else None,
            "group": {
                "id": self.group.id,
                "name": self.group.name
            } if self.group else None
        }
