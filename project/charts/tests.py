from django.urls import reverse
from rest_framework.test import APIClient

from chart_groups.models import ChartGroup
from chart_tags.models import ChartTag
from chart_types.models import ChartType
from core.tests.utils import FZCAPITestCase
from games.models import Game
from .models import Chart


class IndexTest(FZCAPITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.game = Game(name="BS F-Zero Grand Prix 2")
        cls.game.save()
        cls.ct1 = ChartType(
            name="CT1", game=cls.game, format_spec=[], order_ascending=True)
        cls.ct1.save()
        cls.cg_mc4 = ChartGroup(
            name="Mute City IV", order_in_parent=1, game=cls.game)
        cls.cg_mc4.save()
        cls.cg_bb2 = ChartGroup(
            name="Big Blue II", order_in_parent=2, game=cls.game)
        cls.cg_bb2.save()

        cls.chart_mc4c = Chart(
            name="Course Time", order_in_group=1, chart_group=cls.cg_mc4,
            chart_type=cls.ct1)
        cls.chart_mc4c.save()
        cls.chart_mc4l = Chart(
            name="Lap Time", order_in_group=2, chart_group=cls.cg_mc4,
            chart_type=cls.ct1)
        cls.chart_mc4l.save()
        cls.chart_bb2c = Chart(
            name="Course Time", order_in_group=1, chart_group=cls.cg_bb2,
            chart_type=cls.ct1)
        cls.chart_bb2c.save()

        cls.tag_course = ChartTag(
            name="Course Time", total_name="Course Total", game=cls.game,
            primary_chart_type=cls.ct1)
        cls.tag_course.save()
        cls.tag_course.charts.add(cls.chart_mc4c, cls.chart_bb2c)

    def test_filter_by_chart_group(self):
        client = APIClient()
        response = client.get(
            reverse('charts:index'), dict(chart_group_id=self.cg_mc4.id))
        self.assertEqual(response.status_code, 200)

        results = response.data['results']
        self.assertEqual(len(results), 2)
        self.assert_dict_equal(
            results[0],
            dict(
                id=self.chart_mc4c.id,
                name="Course Time",
                order_in_group=1,
                chart_group=dict(type='chart-groups', id=str(self.cg_mc4.id)),
                chart_type=dict(type='chart-types', id=str(self.ct1.id)),
                chart_tags=[
                    dict(type='chart-tags', id=str(self.tag_course.id)),
                ],
            ))
        self.assert_dict_equal(
            results[1],
            dict(
                id=self.chart_mc4l.id,
                name="Lap Time",
                order_in_group=2,
                chart_group=dict(type='chart-groups', id=str(self.cg_mc4.id)),
                chart_type=dict(type='chart-types', id=str(self.ct1.id)),
                chart_tags=[],
            ))


class DetailTest(FZCAPITestCase):

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.game = Game(name="BS F-Zero Grand Prix 2")
        cls.game.save()
        cls.ct1 = ChartType(
            name="CT1", game=cls.game, format_spec=[], order_ascending=True)
        cls.ct1.save()
        cls.cg_mc4 = ChartGroup(
            name="Mute City IV", order_in_parent=1, game=cls.game)
        cls.cg_mc4.save()
        cls.chart_mc4c = Chart(
            name="Course Time", order_in_group=1, chart_group=cls.cg_mc4,
            chart_type=cls.ct1)
        cls.chart_mc4c.save()

        cls.tag_course = ChartTag(
            name="Course Time", total_name="Course Total", game=cls.game,
            primary_chart_type=cls.ct1)
        cls.tag_course.save()
        cls.tag_course.charts.add(cls.chart_mc4c)

    def test(self):
        client = APIClient()
        response = client.get(
            reverse('charts:detail', args=[self.chart_mc4c.id]))
        self.assertEqual(response.status_code, 200)

        self.assert_dict_equal(
            response.data,
            dict(
                id=self.chart_mc4c.id,
                name="Course Time",
                order_in_group=1,
                chart_group=dict(type='chart-groups', id=str(self.cg_mc4.id)),
                chart_type=dict(type='chart-types', id=str(self.ct1.id)),
                chart_tags=[
                    dict(type='chart-tags', id=str(self.tag_course.id)),
                ],
            ),
        )

    def test_nonexistent(self):
        chart_id = self.chart_mc4c.id
        self.chart_mc4c.delete()

        client = APIClient()
        response = client.get(reverse('charts:detail', args=[chart_id]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data[0]['code'], 'not_found')
