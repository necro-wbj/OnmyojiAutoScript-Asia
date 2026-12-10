# This Python file uses the following encoding: utf-8
# @author runhey
# github https://github.com/runhey
import re
import time
from cached_property import cached_property
from datetime import timedelta, datetime

from module.base.timer import Timer
from module.atom.image_grid import ImageGrid
from module.atom.ocr import RuleOcr
from module.logger import logger
from module.exception import TaskEnd

from tasks.GameUi.game_ui import GameUi
from tasks.Utils.config_enum import ShikigamiClass
from tasks.KekkaiUtilize.assets import KekkaiUtilizeAssets
from tasks.KekkaiUtilize.config import UtilizeRule, SelectFriendList
from tasks.KekkaiUtilize.utils import CardClass, target_to_card_class
from tasks.Component.ReplaceShikigami.replace_shikigami import ReplaceShikigami
from tasks.GameUi.page import page_main, page_guild
from module.base.utils import point2str
import random

import numpy as np

""" 结界蹭卡 """


class ScriptTask(GameUi, ReplaceShikigami, KekkaiUtilizeAssets):
    last_best_index = 99
    utilize_add_count = 0
    ap_max_num = 0
    jade_max_num = 0
    first_utilize = True

    def run(self):
        con = self.config.kekkai_utilize.utilize_config
        self.ui_get_current_page()
        self.ui_goto(page_guild)

        # 进入寮结界
        self.goto_realm()
        # 育成界面去蹭卡
        if con.utilize_enable:
            self.check_utilize_add()

        # 查看育成满级
        self.check_max_lv(con.shikigami_class)
        # 检查蹭卡收获
        self.check_utilize_harvest()
        # 收体力盒子或者是经验盒子
        self.check_box_ap_or_exp(con.box_ap_enable, con.box_exp_enable, con.box_exp_waste)

        # 收取寮资金和体力
        self.recive_guild_ap_or_assets(con.harvest_guild_max_times)
        if not con.utilize_enable:
            self.set_next_run(task='KekkaiUtilize', finish=True, success=True)
        raise TaskEnd

    def recive_guild_ap_or_assets(self, max_tries: int = 3):
        for i in range(1, max_tries+1):
            self.ui_get_current_page()
            self.ui_goto(page_guild)
            # 在寮的主界面 检查是否有收取体力或者是收取寮资金
            if self.check_guild_ap_or_assets():
                logger.warning(f'第[{i}]次检查寮收获,成功')
                self.ui_goto(page_main)
                break
            else:
                logger.warning(f'第[{i}]次检查寮收获寮收获,失败')
            self.ui_goto(page_main)

    def check_utilize_add(self):
        con = self.config.kekkai_utilize.utilize_config
        while 1:
            self.utilize_add_count += 1
            if self.utilize_add_count >= 5:
                logger.warning('没有合适可以蹭的卡, 5分钟后再次执行蹭卡')
                self.push_notify(content=f"没有合适可以蹭的卡, 5分钟后再次执行蹭卡")
                self.set_next_run(task='KekkaiUtilize', target=datetime.now() + timedelta(minutes=5))
                return

            # 无论收不收到菜，都会进入看看至少看一眼时间还剩多少
            time.sleep(0.5)
            # 进入育成界面
            self.realm_goto_grown()
            self.screenshot()

            if not self.appear(self.I_UTILIZE_ADD):
                remaining_time = self.O_UTILIZE_RES_TIME.ocr(self.device.image)
                if not isinstance(remaining_time, timedelta):
                    logger.warning('Ocr remaining time error')
                logger.info(f'Utilize remaining time: {remaining_time}')
                # 已经蹭上卡了，设置下次蹭卡时间  # 减少30秒
                # remaining_time = remaining_time - timedelta(seconds=30)
                next_time = datetime.now() + remaining_time
                self.set_next_run(task='KekkaiUtilize', target=next_time)
                return
            if not self.grown_goto_utilize():
                logger.info('Utilize failed, exit')
            # 开始执行寄养
            if self.run_utilize(con.select_friend_list, con.shikigami_class, con.shikigami_order):
                # 退出寮结界
                self.back_guild()
                # 进入寮结界
                self.goto_realm()
            else:
                self.back_realm()

    def check_max_lv(self, shikigami_class: ShikigamiClass = ShikigamiClass.N):
        """
        在结界界面，进入式神育成，检查是否有满级的，如果有就换下一个
        退出的时候还是结界界面
        :return:
        """
        self.realm_goto_grown()
        if self.appear(self.I_RS_LEVEL_MAX):
            # 存在满级的式神
            logger.info('Exist max level shikigami and replace it')
            self.unset_shikigami_max_lv()
            self.switch_shikigami_class(shikigami_class)
            self.set_shikigami(shikigami_order=7, stop_image=self.I_RS_NO_ADD)
        else:
            logger.info('No max level shikigami')
        if self.detect_no_shikigami():
            logger.warning('There are no any shikigami grow room')
            self.switch_shikigami_class(shikigami_class)
            self.set_shikigami(shikigami_order=7, stop_image=self.I_RS_NO_ADD)

        # 回到结界界面
        while 1:
            self.screenshot()

            if self.appear(self.I_REALM_SHIN) and self.appear(self.I_SHI_GROWN):
                self.screenshot()
                if not self.appear(self.I_REALM_SHIN):
                    continue
                break
            if self.appear_then_click(self.I_UI_BACK_BLUE, interval=2.5):
                continue

    def check_guild_ap_or_assets(self, ap_enable: bool = True, assets_enable: bool = True) -> bool:
        """
        在寮的主界面 检查是否有收取体力或者是收取寮资金
        如果有就顺带收取
        :return:
        """
        timer_check = Timer(2)
        timer_check.start()
        click_ap = False
        while 1:
            self.screenshot()

            # 获得奖励
            if self.ui_reward_appear_click():
                timer_check.reset()
                continue

            if timer_check.reached():
                return False

            if click_ap and not self.appear(self.I_GUILD_AP) and not self.appear(self.I_UI_REWARD):
                return True

            # 关闭展开的寮活动横幅
            if self.appear_then_click(self.I_GUILD_EXPAND):
                timer_check.reset()
                continue

            # 资金收取确认
            if self.appear_then_click(self.I_GUILD_ASSETS_RECEIVE, interval=1):
                time.sleep(1)
                timer_check.reset()
                continue

            # 收资金
            if self.appear_then_click(self.I_GUILD_ASSETS, interval=1.5, threshold=0.6):
                timer_check.reset()
                continue

            # 收体力
            if self.appear_then_click(self.I_GUILD_AP, interval=1):
                # 等待1秒，看到获得奖励
                time.sleep(1)
                logger.info('appear_click guild_ap success')
                if self.ui_reward_appear_click(True):
                    logger.info('appear_click reward success')
                    click_ap = True
                    timer_check.reset()
                continue

    def goto_realm(self):
        """
        从寮的主界面进入寮结界
        :return:
        """
        while 1:
            self.screenshot()
            if self.appear(self.I_REALM_SHIN):
                break
            if self.appear(self.I_SHI_DEFENSE):
                break
            if self.appear_then_click(self.I_PLANT_TREE_CLOSE):
                continue
            if self.appear_then_click(self.I_GUILD_REALM, interval=1):
                continue

    def check_box_ap_or_exp(self, ap_enable: bool = True, exp_enable: bool = True, exp_waste: bool = True) -> bool:
        """
        顺路检查盒子
        :param ap_enable:
        :param exp_enable:
        :return:
        """

        # 退出到寮结界
        def _exit_to_realm():
            # 右上方关闭红色
            while 1:
                self.screenshot()
                if self.appear(self.I_REALM_SHIN):
                    break
                if self.appear_then_click(self.I_UI_BACK_RED, interval=1):
                    continue

        # 先是体力盒子
        def _check_ap_box(appear: bool = False):
            if not appear:
                return False
            # 点击盒子
            timer_ap = Timer(6)
            timer_ap.start()
            while 1:
                self.screenshot()

                if self.appear(self.I_UI_REWARD):
                    while 1:
                        self.screenshot()
                        if not self.appear(self.I_UI_REWARD):
                            break
                        if self.appear_then_click(self.I_UI_REWARD, self.C_UI_REWARD, interval=1, threshold=0.6):
                            continue
                    logger.info('Reward box')
                    break

                if self.appear_then_click(self.I_BOX_AP, interval=1):
                    continue
                if self.appear_then_click(self.I_AP_EXTRACT, interval=2):
                    continue
                if timer_ap.reached():
                    logger.warning('Extract ap box timeout')
                    break
            logger.info('Extract AP box finished')
            _exit_to_realm()

        # 经验盒子
        def _check_exp_box(appear: bool = False):
            if not appear:
                logger.info('No exp box')
                return False

            time_exp = Timer(12)
            time_exp.start()
            while 1:
                if time_exp.reached():
                    logger.warning('Extract exp box timeout')
                    break
                self.screenshot()
                # 如果出现结界皮肤， 表示收取好了
                if self.appear(self.I_REALM_SHIN) and not self.appear(self.I_BOX_EXP, threshold=0.6):
                    logger.info('如果出现结界皮肤， 表示收取好了')
                    break
                # 如果出现收取确认，表明进入到了有满级的
                if self.appear(self.I_UI_CONFIRM):
                    self.screenshot()
                    if not self.appear(self.I_UI_CANCEL):
                        logger.info('No cancel button')
                        continue
                    if exp_waste:
                        check_button = self.I_UI_CONFIRM
                    else:
                        check_button = self.I_UI_CANCEL
                    while 1:
                        self.screenshot()
                        if not self.appear(check_button):
                            break
                        if self.appear_then_click(check_button, interval=1):
                            continue
                    break

                if self.appear(self.I_EXP_EXTRACT):
                    # 如果达到今日领取的最大，就不领取了
                    cur, res, totol = self.O_BOX_EXP.ocr(self.device.image)
                    if cur == res == totol == 0:
                        continue
                    if cur == totol and cur + res == totol:
                        logger.info('Exp box reach max do not collect')
                        break
                if self.appear_then_click(self.I_BOX_EXP, threshold=0.6, interval=1):
                    logger.info('Click exp box and wait extract')
                    self.wait_until_stable(self.I_EXP_EXTRACT)
                    continue
                if self.appear_then_click(self.I_EXP_EXTRACT, interval=1):
                    continue

            _exit_to_realm()

        self.screenshot()
        box_ap = self.appear(self.I_BOX_AP)
        box_exp = self.appear(self.I_BOX_EXP, threshold=0.6) or self.appear(self.I_BOX_EXP_MAX, threshold=0.6)
        if ap_enable:
            _check_ap_box(box_ap)
        if exp_enable:
            _check_exp_box(box_exp)

    def check_utilize_harvest(self) -> bool:
        """
        在寮结界界面检查是否有收获
        :return: 如果没有返回False, 如果有就收菜返回True
        """
        self.screenshot()
        appear = self.appear(self.I_UTILIZE_EXP)
        if not appear:
            logger.info('No utilize harvest')
            return False

        # 收获
        self.ui_get_reward(self.I_UTILIZE_EXP)
        return True

    def realm_goto_grown(self):
        """
        进入式神育成界面
        :return:
        """
        while 1:
            self.screenshot()

            if self.in_shikigami_growth():
                break

            if self.appear_then_click(self.I_SHI_GROWN, interval=1):
                continue
        logger.info('Enter shikigami grown')

    def grown_goto_utilize(self):
        """
        从式神育成界面到 蹭卡界面
        :return:
        """
        self.screenshot()
        if not self.appear(self.I_UTILIZE_ADD):
            logger.warning('No utilize add')
            return False

        while 1:
            self.screenshot()

            if self.appear(self.I_U_ENTER_REALM):
                break
            if self.appear_then_click(self.I_UTILIZE_ADD, interval=2):
                #wait 5 sec for let it loading or 2nd click will close it
                time.sleep(5)
                continue
        logger.info('Enter utilize')
        return True

    def switch_friend_list(self, friend: SelectFriendList = SelectFriendList.SAME_SERVER) -> bool:
        """
        切换不同的服务区
        :param friend:
        :return:
        """
        logger.info('Switch friend list to %s', friend)
        if friend == SelectFriendList.SAME_SERVER:
            check_image = self.I_UTILIZE_FRIEND_GROUP
        else:
            check_image = self.I_UTILIZE_ZONES_GROUP

        timer_click = Timer(1)
        timer_click.start()
        while 1:
            self.screenshot()
            if self.appear(check_image):
                break
            if timer_click.reached():
                timer_click.reset()
                x, y = check_image.coord()
                self.device.click(x=x, y=y, control_name=check_image.name)
        if friend == SelectFriendList.DIFFERENT_SERVER:
            time.sleep(1)
        time.sleep(0.5)

    @cached_property
    def order_targets(self) -> ImageGrid:
        rule = self.config.kekkai_utilize.utilize_config.utilize_rule
        if rule == UtilizeRule.DEFAULT:
            return ImageGrid([self.I_U_FISH_6, self.I_U_TAIKO_6, self.I_U_FISH_5, self.I_U_TAIKO_5])
        elif rule == UtilizeRule.FISH:
            return ImageGrid([self.I_U_FISH_6, self.I_U_FISH_5])
        elif rule == UtilizeRule.TAIKO:
            return ImageGrid([self.I_U_TAIKO_6, self.I_U_TAIKO_5])
        else:
            logger.error('Unknown utilize rule')
            raise ValueError('Unknown utilize rule')

    @cached_property
    def order_cards(self) -> list[CardClass]:
        rule = self.config.kekkai_utilize.utilize_config.utilize_rule
        result = []
        if rule == UtilizeRule.DEFAULT:
            result = [CardClass.FISH6, CardClass.TAIKO6, CardClass.FISH5, CardClass.TAIKO5,
                      CardClass.TAIKO4, CardClass.FISH4, CardClass.TAIKO3, CardClass.FISH3]
        elif rule == UtilizeRule.FISH:
            result = [CardClass.FISH6, CardClass.FISH5,
                      CardClass.TAIKO6, CardClass.TAIKO5, CardClass.FISH4, CardClass.TAIKO4, CardClass.FISH3,
                      CardClass.TAIKO3]
        elif rule == UtilizeRule.TAIKO:
            result = [CardClass.TAIKO6, CardClass.TAIKO5,
                      CardClass.FISH6, CardClass.FISH5, CardClass.TAIKO4, CardClass.FISH4, CardClass.TAIKO3,
                      CardClass.FISH3]
        else:
            logger.error('Unknown utilize rule')
            raise ValueError('Unknown utilize rule')
        return result

    def run_utilize(self, friend: SelectFriendList = SelectFriendList.SAME_SERVER,
                    shikigami_class: ShikigamiClass = ShikigamiClass.N,
                    shikigami_order: int = 7):
        """
        执行寄养
        :param shikigami_class:
        :param friend:
        :param rule:
        :return:
        """
        logger.hr('Start utilize')
        if(self.IS_CN_SERVER):
            if self.first_utilize:
                self.swipe(self.S_U_END, interval=3)
                self.first_utilize = False
                if friend == SelectFriendList.SAME_SERVER:
                    self.switch_friend_list(SelectFriendList.DIFFERENT_SERVER)
                    self.switch_friend_list(SelectFriendList.SAME_SERVER)
                else:
                    self.switch_friend_list(SelectFriendList.SAME_SERVER)
                    self.switch_friend_list(SelectFriendList.DIFFERENT_SERVER)
            else:
                self.switch_friend_list(friend)

        # --------------- 结界卡选择 ---------------
        if not self._select_optimal_resource_card():
            return False

        # 找到卡,重置次数
        self.utilize_add_count = 0
        logger.info('开始执行进入结界蹭卡流程')
        self.screenshot()
        # 进入结界
        if not self.appear(self.I_U_ENTER_REALM):
            logger.warning('Cannot find enter realm button')
            # 可能是滑动的时候出错
            logger.warning('The best reason is that the swipe is wrong')
            return
        wait_timer = Timer(20)
        wait_timer.start()
        while 1:
            self.screenshot()
            if self.appear(self.I_U_ADD_1) or self.appear(self.I_U_ADD_2):
                logger.info('Appear enter friend realm button')
                break
            if self.appear(self.I_CHECK_FRIEND_REALM_1):
                self.wait_until_stable(self.I_CHECK_FRIEND_REALM_1)
                logger.info('Appear enter friend realm button')
                break
            if self.appear(self.I_CHECK_FRIEND_REALM_3):
                self.wait_until_stable(self.I_CHECK_FRIEND_REALM_3)
                logger.info('Appear enter friend realm button')
                break
            if wait_timer.reached():
                self.save_image(wait_time=0, push_flag=False, content='进入好友结界超时', image_type='png')
                logger.warning('Appear friend realm timeout')
                return
            if self.appear_then_click(self.I_CHECK_FRIEND_REALM_2, interval=1.5):
                logger.info('Click too fast to enter the friend\'s realm pool')
                continue
            if self.appear_then_click(self.I_U_ENTER_REALM, interval=2.5):
                time.sleep(0.5)
                continue
        logger.info('Enter friend realm')

        # 判断好友的有两个位置还是一个坑位
        stop_image = None
        self.screenshot()
        if self.appear(self.I_U_ADD_1):  # 右侧第一个有（无论左侧有没有）
            logger.info('Right side has one')
            stop_image = self.I_U_ADD_1
        elif self.appear(self.I_U_ADD_2) and not self.appear(self.I_U_ADD_1):  # 右侧第二个有 但是最左边的没有，这表示只留有一个坑位
            logger.info('Right side has two')
            stop_image = self.I_U_ADD_2
        if not stop_image:
            # 没有坑位可能是其他人的手速太快了抢占了
            self.save_image(content='没有坑位了', wait_time=0, push_flag=False, image_type='png')
            logger.warning('没有坑位可能是其他人的手速太快了抢占了')
            return True
        # 切换式神的类型
        self.switch_shikigami_class(shikigami_class)
        # 上式神
        self.set_shikigami(shikigami_order, stop_image)
        return True

    # ======================================================================
    # 自訂蹭卡流程：不依賴卡種圖片，逐列點開名單用 OCR 判斷卡種與數值
    #   1) 勾玉（太鼓）與體力（斗魚）優先，用「數值 / 該卡種滿值」比較誰較好
    #   2) 名單裡沒有勾玉/斗魚時，不挑卡種，隨便蹭一張（不再整輪失敗）
    #   3) 滿值的勾玉/斗魚卡（太鼓 76、斗魚 151）看到就直接蹭
    # 流程與原版相同分兩輪：第一輪掃描記錄最佳卡 → 重新進入名單 → 第二輪選中它
    # ======================================================================
    PRIORITY_FULL = {'太鼓': 76, '斗鱼': 151}   # 各卡種滿值（6 星）
    ROW_YS = (228, 336, 442, 548)               # 好友名單每屏 4 列的中心 y（1280x720）
    ROW_X, ROW_W, ROW_H = 545, 58, 50           # 卡片圖示欄的點擊範圍
    LIST_BOX = (300, 160, 620, 600)             # 判斷名單是否已滑到底的比對區域 (x0, y0, x1, y1)
    MAX_SCREENS = 10                            # 一輪最多看幾屏
    # 卡片面板上「未放置」字樣的位置；名單是有卡的排前面，看到未放置代表後面都沒卡了
    O_CARD_STATE = RuleOcr(roi=(790, 350, 185, 42), area=(790, 350, 185, 42), mode="Single",
                           method="Default", keyword="", name="card_state")
    pick_target = None                          # 第二輪要選的卡 (卡種, 最低數值)；卡種 'any' 表示任何卡

    def _select_optimal_resource_card(self):
        """回傳 True 表示已選中卡片（接著會按「進入結界」）；False 表示需要重新進入名單再選"""
        target, self.pick_target = self.pick_target, None
        if target is None:
            logger.hr('蹭卡第一輪：掃描名單', 2)
            result = self._scan_cards(confirm=None)
            if result is True:
                return True
            if result is None:
                logger.warning('名單中沒有任何可蹭的卡')
                return False
            self.pick_target = result
            logger.info(f'📝 最佳卡：{result[0]} {result[1]}，重新進入名單選卡')
            return False

        logger.hr(f'蹭卡第二輪：選擇 {target[0]} ≥ {target[1]}', 2)
        if self._scan_cards(confirm=target) is True:
            return True
        logger.warning('第二輪沒找到目標卡（可能被別人蹭走了），下次重新掃描')
        return False

    def _classify_card(self) -> tuple:
        """讀取目前選中卡片的收益文字，回傳 (卡種, 數值, 原文)；卡種為 太鼓 / 斗鱼 / other / empty"""
        self.screenshot()
        raw = str(self.O_CARD_NUM.ocr(self.device.image) or '').strip()
        if not raw:
            return 'empty', 0, raw
        if any(c in raw for c in ('勾', '玉')):
            card_type = '太鼓'
        elif any(c in raw for c in ('体', '體', 'カ', '力')):
            card_type = '斗鱼'
        else:
            card_type = 'other'
        match = re.search(r'\d+', re.sub(r'[^\d+]', '', raw))
        value = int(match.group()) if match else 0
        return card_type, value, raw

    # 數值 / 滿值 → 星級（太鼓實測 50/59/67/76 = 3/4/5/6 星）
    STAR_RATIOS = ((0.99, 6), (0.85, 5), (0.75, 4), (0.64, 3), (0.50, 2))

    def _card_star(self, card_type: str, value: int) -> int:
        ratio = value / self.PRIORITY_FULL[card_type]
        for limit, star in self.STAR_RATIOS:
            if ratio >= limit:
                return star
        return 1

    def _card_score(self, card_type: str, value: int):
        """
        優先度：6星太鼓 > 6星斗魚 > 5星太鼓 > 5星斗魚 > …（同星級太鼓優先，再比數值）
        回傳 (星級, 太鼓=1/斗魚=0, 數值)；其他卡 (0, 0, 0)，只在沒有勾玉/斗魚時才會被選
        """
        if card_type in self.PRIORITY_FULL and value > 0:
            return self._card_star(card_type, value), 1 if card_type == '太鼓' else 0, value
        if card_type in ('other', '太鼓', '斗鱼'):
            return 0, 0, 0
        return None

    def _scan_cards(self, confirm=None):
        """
        逐屏、逐列點開名單上的卡。
        confirm=None：掃描模式，看到滿值勾玉/斗魚直接回傳 True，否則回傳最佳 (卡種, 數值) 或 None
        confirm=(卡種, 數值)：確認模式，點到符合的卡就回傳 True（卡已選中），找不到回傳 None
        """
        best = None  # (score, card_type, value)
        for screen in range(self.MAX_SCREENS):
            for row, y in enumerate(self.ROW_YS):
                self.C_SELECT_CARD.roi_front = (self.ROW_X, y - self.ROW_H // 2, self.ROW_W, self.ROW_H)
                self.C_SELECT_CARD.roi_back = self.C_SELECT_CARD.roi_front
                self.click(self.C_SELECT_CARD)
                time.sleep(1.5)  # 等卡片詳情載入
                card_type, value, raw = self._classify_card()
                if card_type == 'empty':
                    if self._is_unplaced():
                        logger.info(f'第{screen}屏 第{row + 1}列 | 未放置，後面的好友都沒放卡，停止往下找')
                        return self._scan_result(best, confirm)
                    continue
                logger.info(f'第{screen}屏 第{row + 1}列 | {card_type} {value} ({raw})')

                if confirm is not None:
                    want_type, want_value = confirm
                    if want_type == 'any' or (card_type == want_type and value >= want_value):
                        self.save_image(push_flag=False, wait_time=0, content=f'🎉 確認蹭卡（{card_type}: {value}）')
                        return True
                    continue

                score = self._card_score(card_type, value)
                if score is None:
                    continue
                if score[0] == 6 and card_type == '太鼓':
                    message = f'🎉 6星太鼓直接蹭 | {card_type}: {value}'
                    logger.info(message)
                    self.save_image(push_flag=False, wait_time=0, content=message)
                    return True
                if best is None or score > best[0]:
                    best = (score, card_type, value)

            if not self._swipe_next_screen():
                break

        return self._scan_result(best, confirm)

    def _is_unplaced(self) -> bool:
        state = str(self.O_CARD_STATE.ocr(self.device.image) or '')
        return '未放' in state or '放置' in state

    def _scan_result(self, best, confirm):
        if confirm is not None:
            return None
        if best is None:
            return None
        logger.info(f'最佳卡：{best[0][0]}星 {best[1]} {best[2]}')
        if best[1] not in self.PRIORITY_FULL or best[0][0] <= 0:
            logger.info('名單裡沒有勾玉/斗魚卡，改為任何卡都蹭')
            return 'any', 0
        return best[1], best[2]

    def _swipe_next_screen(self) -> bool:
        """往下滑一屏；畫面沒變（已到底）回傳 False"""
        x0, y0, x1, y1 = self.LIST_BOX
        self.screenshot()
        before = self.device.image[y0:y1, x0:x1].astype(np.int16)
        self.perform_swipe_action()
        self.screenshot()
        after = self.device.image[y0:y1, x0:x1].astype(np.int16)
        if np.abs(before - after).mean() < 3:
            logger.info('名單已到底')
            return False
        return True

    def perform_swipe_action(self):
        """往下滑一屏。用設定的控制方式（例如 MaaTouch）慢速拖曳，失敗才退回 ADB"""
        safe_pos_x = random.randint(340, 600)
        safe_pos_y = random.randint(500, 565)
        p1 = (safe_pos_x, safe_pos_y)
        p2 = (safe_pos_x, safe_pos_y - 416)
        logger.info('Swipe %s -> %s' % (point2str(*p1), point2str(*p2)))
        try:
            # 慢速拖曳避免慣性滑過頭；控制名稱不重複，避免被判定為重複點擊
            self.device.swipe(p1, p2, duration=(1.0, 1.2), control_name=f'KU_SWIPE_{random.randint(0, 9999)}')
        except Exception as e:
            logger.warning(f'Swipe with configured control failed ({e}), fallback to adb')
            self.device.swipe_adb(p1, p2, duration=2)
        self.device.click_record_clear()
        time.sleep(2)

    def check_card_num(self) -> tuple[str, int]:
        """优化版数值提取方法，返回结界卡类型及对应数值"""
        self.screenshot()
        # OCR识别
        raw_text = self.O_CARD_NUM.ocr(self.device.image)
        # logger.info(f'OCR原始结果: {raw_text}')

        # 判断结界卡类型
        if any(c in raw_text for c in ['体', 'カ', '力']):
            card_type = '斗鱼'
        elif any(c in raw_text for c in ['勾', '玉']):
            card_type = '太鼓'
        else:
            logger.warning(f'结界卡类型识别失败，原始内容: {raw_text}')
            # self.push_notify(content=f'结界卡类型识别失败: {raw_text}')
            return 'unknown', 0  # 未知类型返回0

        # 提取纯数字部分（兼容带+号的情况，如+100）
        cleaned = re.sub(r'[^\d+]', '', raw_text)  # 保留数字和加号
        match = re.search(r'\d+', cleaned)  # 匹配连续数字

        try:
            value = int(match.group()) if match else 0
        except ValueError:
            logger.warning(f'数值转换异常，清理后文本: {cleaned}')
            value = 0

        if value <= 0:
            self.push_notify(content=f'数值异常: {raw_text} -> 解析值: {value}')
            return card_type, 0

        # logger.info(f'识别成功: 卡类型: {card_type}, 数值: {value}')
        return card_type, value

    def back_guild(self):
        """
        回到寮的界面
        :return:
        """
        logger.info("回到寮的界面")
        while 1:
            self.screenshot()

            if self.appear(self.I_GUILD_INFO):
                break
            if self.appear(self.I_GUILD_REALM):
                break
            if self.appear_then_click(self.I_PLANT_TREE_CLOSE):
                continue

            if self.appear_then_click(self.I_UI_BACK_RED, interval=1):
                continue
            if self.appear_then_click(self.I_UI_BACK_BLUE, interval=1):
                continue
            if self.appear_then_click(self.I_UI_BACK_YELLOW, interval=1):
                continue

    def back_realm(self):
        # 回到寮结界
        while 1:
            self.screenshot()
            if self.appear(self.I_REALM_SHIN):
                break
            if self.appear(self.I_SHI_DEFENSE):
                break
            if self.appear_then_click(self.I_UI_BACK_RED, interval=1):
                continue
            if self.appear_then_click(self.I_UI_BACK_BLUE, interval=1):
                continue


if __name__ == "__main__":
    from module.config.config import Config
    from module.device.device import Device

    c = Config('oas1')
    d = Device(c)
    t = ScriptTask(c, d)
    t.run()
    # t.check_utilize_add()
    # t.check_card_num('勾玉', 67)
    # t.screenshot()
    # print(t.appear(t.I_BOX_EXP, threshold=0.6))
    # print(t.appear(t.I_BOX_EXP_MAX, threshold=0.6))
