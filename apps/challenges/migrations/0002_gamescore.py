from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('challenges', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='GameScore',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('game_id', models.CharField(
                    choices=[
                        ('puzzle',     "Kod Yig'uvchi"),
                        ('memory',     'Xotira Kartalar'),
                        ('bugfinder',  'Bug Ovchi'),
                        ('loop',       'Loop Simulyator'),
                        ('js',         'JS Maydoni'),
                        ('html',       'Veb-sahifa Qur'),
                        ('calculator', 'Kalkulyator Qur'),
                        ('python',     'Python Viktorina'),
                        ('blocks',     'Kod Bloklari'),
                    ],
                    db_index=True,
                    max_length=30,
                )),
                ('score',     models.PositiveIntegerField(default=0)),
                ('max_score', models.PositiveIntegerField(default=0)),
                ('time_sec',  models.FloatField(default=0.0)),
                ('xp_earned', models.PositiveIntegerField(default=0)),
                ('played_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='game_scores',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'ordering': ['-score', 'time_sec'],
            },
        ),
        migrations.AddIndex(
            model_name='gamescore',
            index=models.Index(fields=['game_id', '-score'], name='chall_game_id_score_idx'),
        ),
        migrations.AddIndex(
            model_name='gamescore',
            index=models.Index(fields=['user', 'game_id'], name='chall_user_game_idx'),
        ),
    ]
