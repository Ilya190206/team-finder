from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.core.files.base import ContentFile
from PIL import Image, ImageDraw, ImageFont
import io
import random


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class Skill(models.Model):
    name = models.CharField(max_length=124, unique=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=124)
    surname = models.CharField(max_length=124)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    phone = models.CharField(max_length=12, unique=True, null=True, blank=True)
    github_url = models.URLField(blank=True)
    about = models.TextField(max_length=256, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    # Навыки для Варианта 2
    skills = models.ManyToManyField(Skill, blank=True, related_name='users')

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']

    def __str__(self):
        return f'{self.name} {self.surname}'

    def save(self, *args, **kwargs):
        # Генерация аватарки, если её нет
        if not self.avatar:
            self.avatar = self.generate_avatar()
        super().save(*args, **kwargs)

    def generate_avatar(self):
        # Создаем картинку с буквой имени
        size = (200, 200)
        # Приятные пастельные цвета
        colors = ['#FFB6C1', '#ADD8E6', '#90EE90', '#FFD700', '#DDA0DD', '#F08080']
        bg_color = random.choice(colors)
        
        img = Image.new('RGB', size, color=bg_color)
        draw = ImageDraw.Draw(img)
        
        # Берем первую букву имени (в верхнем регистре)
        letter = self.name[0].upper() if self.name else 'U'
        
        # Пытаемся загрузить шрифт, если нет - используем дефолтный
        try:
            # Для Windows это стандартный шрифт Arial
            font = ImageFont.truetype("arial.ttf", 100)
        except IOError:
            font = ImageFont.load_default()
            
        # Вычисляем позицию для центрирования (примерно)
        bbox = draw.textbbox((0, 0), letter, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        x = (size[0] - text_width) / 2
        y = (size[1] - text_height) / 2 - 20 # немного корректируем высоту

        draw.text((x, y), letter, fill="#333333", font=font)

        # Сохраняем в байты
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        
        # Возвращаем ContentFile для сохранения в ImageField
        return ContentFile(buffer.getvalue(), name=f'{self.email}_avatar.png')