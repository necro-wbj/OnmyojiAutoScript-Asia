from tasks.ActivityShikigami.assets import ActivityShikigamiAssets as asa
from tasks.GameUi.page import Page, page_main, page_act_list_climb_act, page_reward, random_click, page_failed, page_battle, page_shikigami_records
from tasks.GlobalGame.assets import GlobalGameAssets as gga
from tasks.GameUi.assets import GameUiAssets as G
from tasks.base_task import BaseTask as BT

# 爬塔活动界面
page_climb_act = Page(asa.I_CHECK_SHI)
page_climb_act.additional = [gga.I_UI_REWARD, asa.I_SKIP_CONFIRM, asa.I_SKIP_BUTTON, asa.I_RED_EXIT, asa.I_RED_EXIT_2]
page_climb_act.link(button=G.I_BACK_Y, destination=page_main)
page_act_list_climb_act.link(button=G.I_ACT_LIST_GOTO_ACT, destination=page_climb_act)
# page_main.link(button=[asa.I_SHI, asa.I_TOGGLE_BUTTON], destination=page_climb_act)  # 改由 script_task.home_main 自行按 I_TOGGLE_BUTTON
page_main.link(button=asa.I_SHI, destination=page_climb_act)
# 爬塔活动副界面 (磐長故地地圖, 左側清單進入各挑戰頁)
page_climb_act_2 = Page(asa.I_CHECK_BATTLE)
page_climb_act_2.additional = [asa.I_ACT_MAP_SWITCH, asa.I_PASS_ACT_LOCAT, asa.I_SKIP_BUTTON, asa.I_RED_EXIT,
                               asa.I_RED_EXIT_2, asa.I_BLANK_CLOSE]
page_climb_act_2.link(button=asa.I_BACK_MAP, destination=page_climb_act)
page_climb_act.link(button=asa.I_BATTLE, destination=page_climb_act_2)
# 门票爬塔活动界面 (戰場攻佔)
page_climb_act_pass = Page(asa.I_CHECK_PASS)
page_climb_act_pass.additional = [asa.I_SKIP_BUTTON, gga.I_UI_REWARD, asa.I_RED_EXIT, ]
page_climb_act_pass.link(button=G.I_BACK_Y, destination=page_climb_act_2)
page_climb_act_2.link(button=asa.I_ENTRY_PASS, destination=page_climb_act_pass)
# 体力爬塔活动界面 (古蹟演武)
page_climb_act_ap = Page(asa.I_CHECK_AP)
page_climb_act_ap.additional = [asa.O_ENTRY_ACTIVITY, asa.I_SKIP_BUTTON, asa.I_TOGGLE_BUTTON, gga.I_UI_REWARD,
                                asa.I_RED_EXIT]
page_climb_act_ap.link(button=G.I_BACK_Y, destination=page_climb_act_2)
page_climb_act_2.link(button=asa.I_ENTRY_AP, destination=page_climb_act_ap)
# 100体爬塔活动界面 (剎那試煉)
page_climb_act_ap100 = Page(asa.I_CHECK_AP100)
page_climb_act_ap100.additional = [asa.I_SKIP_BUTTON, gga.I_UI_REWARD, asa.I_RED_EXIT]
page_climb_act_ap100.link(button=G.I_BACK_Y, destination=page_climb_act_2)
page_climb_act_2.link(button=asa.I_ENTRY_AP100, destination=page_climb_act_ap100)
# 爬塔活动boss战界面 (亞服活動尚未支援, 先註解)
# page_climb_act_boss = Page(asa.I_CHECK_BOSS)
# page_climb_act_boss.additional = [BT.I_UI_BACK_RED, asa.I_SKIP_BUTTON]
# page_climb_act_boss.link(button=G.I_BACK_Y, destination=page_climb_act)
# page_climb_act.link(button=asa.I_BOSS, destination=page_climb_act_boss)
# 爬塔活动加成界面
page_climb_act_buff = Page(asa.I_CHECK_BUFF)
page_climb_act_buff.additional = [BT.I_UI_BACK_RED, asa.I_SKIP_BUTTON]
page_climb_act_buff.link(button=G.I_BACK_Y, destination=page_climb_act)
page_climb_act.link(button=asa.I_BUFF_CHANGE_BUTTON, destination=page_climb_act_buff)

page_reward.link(button=random_click(), destination=page_climb_act_pass)
page_reward.link(button=random_click(), destination=page_climb_act_ap)
page_reward.link(button=random_click(), destination=page_climb_act_ap100)
# page_reward.link(button=random_click(), destination=page_climb_act_boss)

page_failed.link(button=random_click(), destination=page_climb_act_pass)
page_failed.link(button=random_click(), destination=page_climb_act_ap)
page_failed.link(button=random_click(), destination=page_climb_act_ap100)
# page_failed.link(button=random_click(), destination=page_climb_act_boss)
