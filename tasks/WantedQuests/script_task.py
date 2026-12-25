# This Python file uses the following encoding: utf-8
# @author runhey
# github https://github.com/runhey
from datetime import timedelta, time, datetime
from time import sleep
from typing import List

import re
import cv2
from cached_property import cached_property

from module.atom.image import RuleImage
from module.atom.ocr import RuleOcr
from module.base.timer import Timer
from module.exception import TaskEnd
from module.logger import logger
from tasks.Component.Costume.config import MainType
from tasks.Component.GeneralBattle.config_general_battle import GeneralBattleConfig
from tasks.GameUi.page import page_main, page_exploration, page_shikigami_records
from tasks.Secret.script_task import ScriptTask as SecretScriptTask
from tasks.WantedQuests.assets import WantedQuestsAssets
from tasks.WantedQuests.config import CooperationType, CooperationSelectMask
from tasks.WantedQuests.explore import WQExplore, ExploreWantedBoss


class ScriptTask(WQExplore, SecretScriptTask, WantedQuestsAssets):
    want_strategy_excluding: list[list] = []  # 不需要执行的
    # 追踪界面(显示"前往"按钮的界面,左上角位置,神秘任务不好使)显示以下名称时,任务不再执行
    unwanted_boss_name_list: list = []

    def run(self):
        con = self.config.model.wanted_quests
        unwanted_boss_names = con.wanted_quests_config.unwanted_boss_names
        if unwanted_boss_names is not None and unwanted_boss_names != '':
            import re
            self.unwanted_boss_name_list = re.split(r"[，,]", unwanted_boss_names)

        # 自动换御魂
        if con.switch_soul_config.enable:
            self.ui_get_current_page()
            self.ui_goto(page_shikigami_records)
            self.run_switch_soul(con.switch_soul_config.switch_group_team)
        if con.switch_soul_config.enable_switch_by_name:
            self.ui_get_current_page()
            self.ui_goto(page_shikigami_records)
            self.run_switch_soul_by_name(con.switch_soul_config.group_name, con.switch_soul_config.team_name)

        preSuc = False
        if (self.get_config()).cooperation_only:
            preSuc = self.pre_work_cooperation_only()
        else:
            preSuc = self.pre_work()
        if not preSuc:
            # 无法完成预处理 很有可能你已经完成了悬赏任务
            logger.warning('Cannot pre-work')
            logger.warning('You may have completed the reward task')
            self.next_run()
            raise TaskEnd('WantedQuests')

        self.screenshot()
        number_challenge = self.O_WQ_NUMBER.ocr(self.device.image)
        error_count = 0
        while 1:
            self.screenshot()
            if not self.is_wq_remained():
                logger.info("no more wq remained")
                break
            if self.appear(self.I_WQ_BOX):
                logger.info("get reward")
                self.ui_get_reward(self.I_WQ_BOX)
                continue
            if self.appear(self.I_TREASURE_BOX_CLICK):
                logger.info("get treasure")
                self.ui_get_reward(self.I_TREASURE_BOX_CLICK)
                continue
            if error_count > 3:
                logger.warning('failed too many times, exit')
                break
            if self.current_count >= 30:
                logger.error(f'current count {self.current_count} >= 20, exit')
                raise Exception('current count >= 20, exit')
            cu, re, total, area = self.find_wq(self.device.image)
            logger.info(f"find_wq result: current {cu} remain {re} total {total} area {area}")
            if re == -3:
                # 完成动画OCR乱码导致无法解析进度，尝试点击该位置领取奖励
                logger.info('Garbled OCR before 懸賞封印 detected, trying to click for reward')
                self.O_WQ_TEXT_ALL.area = area
                self.click(self.O_WQ_TEXT_ALL)
                sleep(0.8)
                self.screenshot()
                if self.appear(self.I_TRACE_TRUE):
                    # 误点进了追踪详情页，关闭它
                    logger.info('WQ_TRACE_TRUE appeared after clicking garbled entry, closing')
                    self.click(self.C_WQ_TRACE_ONE_CLOSE)
                    sleep(0.5)
                error_count += 1  # 累计错误计数，防止无限循环处理同一个亂碼位置
                continue
            if re == -2:
                logger.info("only completed wanted quests remained")
                self.untrace_all_when_done()
                break
            if re == -1:
                error_count += 1
                # 没找到任务 尝试上滑
                self.swipe(self.S_WQ_LIST_UP, interval=1)
                sleep(1)
                continue
            # 找到任务,执行
            error_count=0
            self.O_WQ_TEXT_ALL.area = area
            self.execute_mission(self.O_WQ_TEXT_ALL, total - cu, number_challenge)
            sleep(1.5)



        # region 旧代码
        # # 第一个位置
        # wq_1_done = False
        # wq_2_done = False
        # while 1:
        #     self.screenshot()
        #     if self.appear(self.I_WQ_BOX):
        #         self.ui_get_reward(self.I_WQ_BOX)
        #         continue
        #     if self.appear(self.I_TREASURE_BOX_CLICK):
        #         self.ui_get_reward(self.I_TREASURE_BOX_CLICK)
        #         continue
        #     if ocr_error_count > 10:
        #         logger.warning('OCR failed too many times, exit')
        #         break
        #     # if self.ocr_appear(self.O_WQ_TEXT_1, interval=1):
        #     if (not wq_1_done) and self.txt_ocr_appear(self.O_WQ_TEXT_1, r".*[封|野]印.*", self.device.image):
        #         # cu, re, total = self.O_WQ_NUM_1.ocr(self.device.image)
        #         cu, re, total = self.process_ocr(self.O_WQ_NUM_1, self.device.image)
        #         if cu == re == total == 0:
        #             logger.warning('OCR failed and have a try')
        #             ocr_error_count += 1
        #             # 尝试打一次
        #             unknown_num = self.O_WQ_NUM_UNKNOWN_1.ocr(self.device.image)
        #             if unknown_num > 14:
        #                 self.execute_mission(self.O_WQ_TEXT_1, 1, number_challenge)
        #         if total > 14:
        #             logger.warning("Total number of wanted quests is greater than 14")
        #             total = total % 10
        #         if cu > total:
        #             logger.warning('Current number of wanted quests is greater than total number')
        #             cu = cu % 10
        #         if cu < total and re != 0:
        #             self.execute_mission(self.O_WQ_TEXT_1, min(total - cu, 20), number_challenge)
        #         if cu == total:
        #             wq_1_done = True
        #
        #     # if self.ocr_appear(self.O_WQ_TEXT_2, interval=1):
        #     if self.txt_ocr_appear(self.O_WQ_TEXT_2, r".*[封|野]印.*", self.device.image):
        #         # cu, re, total = self.O_WQ_NUM_2.ocr(self.device.image)
        #         cu, re, total = self.process_ocr(self.O_WQ_NUM_2, self.device.image)
        #         if cu == re == total == 0:
        #             logger.warning('OCR failed and have a try')
        #             ocr_error_count += 1
        #             # 尝试打一次
        #             unknown_num = self.O_WQ_NUM_UNKNOWN_2.ocr(self.device.image)
        #             if unknown_num > 14:
        #                 self.execute_mission(self.O_WQ_TEXT_2, 1, number_challenge)
        #         if total > 14:
        #             logger.warning("Total number of wanted quests is greater than 14")
        #             total = total % 10
        #         if cu > total:
        #             logger.warning('Current number of wanted quests is greater than total number')
        #             cu = cu % 10
        #         if cu < total and re != 0:
        #             self.execute_mission(self.O_WQ_TEXT_2, min(total - cu, 20), number_challenge)
        #         continue
        #
        #     # 妖气封印或者年兽，那就四分钟后继续
        #     if self.appear(self.I_WQ_D1111) or self.appear(self.I_WQ_NIAN):
        #         logger.warning('Tiger is in the way, wait for 4 minutes')
        #         logger.info('Time to wait for 4 minutes')
        #         self.set_next_run('WantedQuests', target=datetime.now() + timedelta(minutes=4))
        #         raise TaskEnd('WantedQuests')
        #     if self.appear(self.I_WQ_CHECK_TASK):
        #         continue
        #     sleep(1.5)
        #     self.screenshot()
        #     if not self.appear(self.I_WQ_CHECK_TASK):
        #         logger.info('No wanted quests')
        #         break
        # endregion

        self.next_run()
        raise TaskEnd('WantedQuests')

    def next_run(self):
        before_end: time = self.get_config().before_end
        if before_end == time(hour=0, minute=0, second=0):
            self.set_next_run(task='WantedQuests', success=True, finish=True)
            return
        time_delta = timedelta(hours=-before_end.hour, minutes=-before_end.minute, seconds=-before_end.second)
        now_datetime = datetime.now()
        now_time = now_datetime.time()
        if time(hour=5) <= now_time < time(hour=18):
            # 如果是在5点到18点之间，那就设定下一次运行的时间为第二天的5点 + before_end
            next_run_datetime = datetime.combine(now_datetime.date() + timedelta(days=1), time(hour=5))
            next_run_datetime = next_run_datetime + time_delta
        elif time(hour=18) <= now_time < time(hour=23, minute=59, second=59):
            # 如果是在18点到23点59分59秒之间，那就设定下一次运行的时间为第二天的18点 + before_end
            next_run_datetime = datetime.combine(now_datetime.date() + timedelta(days=1), time(hour=18))
            next_run_datetime = next_run_datetime + time_delta
        else:
            # 如果是在0点到5点之间，那就设定下一次运行的时间为今天的18点 + before_end
            next_run_datetime = datetime.combine(now_datetime.date(), time(hour=18))
            next_run_datetime = next_run_datetime + time_delta
        self.set_next_run(task='WantedQuests', target=next_run_datetime)

    def pre_work(self):
        """
        前置工作，
        :return:
        """
        self.ui_get_current_page()
        self.ui_goto(page_main)
        done_timer = Timer(5)
        while 1:
            self.screenshot()
            if self.appear(self.I_TRACE_DISABLE):
                break
            if self.appear_then_click(self.I_WQ_SEAL, interval=1):
                continue
            if self.appear_then_click(self.I_WQ_DONE, interval=1):
                continue
            if self.appear_then_click(self.I_TRACE_ENABLE, interval=1):
                continue
            if self.special_main and self.click(self.C_SPECIAL_MAIN, interval=3):
                logger.info('Click special main left to find wanted quests')
                continue
            if self.appear(self.I_UI_BACK_RED):
                if not done_timer.started():
                    done_timer.start()
            if done_timer.started() and done_timer.reached():
                self.ui_click_until_disappear(self.I_UI_BACK_RED)
                return False
        # 已追踪所有任务
        logger.info('All wanted quests are traced')

        # 存在协作任务则邀请
        self.screenshot()
        if self.appear(self.I_WQ_INVITE_1) or self.appear(self.I_WQ_INVITE_2) or self.appear(self.I_WQ_INVITE_3):
            if self.need_invite_vip():
                self.all_cooperation_invite()
            else:
                self.invite_five()
        self.ui_click_until_disappear(self.I_UI_BACK_RED)
        self.ui_goto(page_exploration)
        return True

    def pre_work_cooperation_only(self):
        #
        if self.ui_get_current_page() != page_main:
            self.ui_goto(page_main)
        # 打开悬赏封印 界面
        done_timer = Timer(5)
        while 1:
            self.screenshot()
            if self.appear(self.I_TRACE_ENABLE) or self.appear(self.I_TRACE_DISABLE):
                break
            if self.appear_then_click(self.I_WQ_SEAL, interval=1):
                continue
            if self.appear_then_click(self.I_WQ_DONE, interval=1):
                continue
            if self.special_main and self.click(self.C_SPECIAL_MAIN, interval=3):
                logger.info('Click special main left to find wanted quests')
                continue
            if self.appear(self.I_UI_BACK_RED):
                if not done_timer.started():
                    done_timer.start()
            if done_timer.started() and done_timer.reached():
                self.ui_click_until_disappear(self.I_UI_BACK_RED)
                return False
        #
        if not (self.appear(self.I_WQ_INVITE_1) or self.appear(self.I_WQ_INVITE_2) or self.appear(self.I_WQ_INVITE_3)):
            logger.info("there is no cooperation quest")
            return False

        # if self.appear(self.I_WQ_INVITE_1):
        #     self.trace_one(self.I_WQ_INVITE_1)
        # if self.appear(self.I_WQ_INVITE_2):
        #     self.trace_one(self.I_WQ_INVITE_2)
        # if self.appear(self.I_WQ_INVITE_3):
        #     self.trace_one(self.I_WQ_INVITE_3)

        # 追踪任务 并邀请
        self.all_cooperation_invite()

        self.ui_click_until_disappear(self.I_UI_BACK_RED)
        self.ui_goto(page_exploration)
        return True

    def trace_one(self, btn: RuleImage):
        """
            参数必须为邀请按钮(I_WQ_INVITE_n ),特定场景,就不做通用的函数了,怪麻烦的,若还有什么奇葩需求,再扩展吧
        @param btn: 邀请按钮,
        @type btn:
        """
        self.screenshot()
        if not self.appear(btn):
            return
        while 1:
            self.screenshot()
            # 追踪成功  或  是现世任务 不需要追踪
            if self.appear(self.I_WQ_TRACE_ONE_ENABLE) or self.appear(self.I_WQ_TRACE_ONE_REALWORLD):
                break
            if self.appear(self.I_WQ_TRACE_ONE_DISABLE):
                self.click(self.I_WQ_TRACE_ONE_DISABLE, interval=1.5)
                continue
            # 根据邀请按钮位置生成 对应的点击位置 打开追踪界面
            # NOTE magic Number

            self.device.click(btn.roi_front[0], btn.roi_front[1] - 40, control_name=str(btn) + ' y-40')
            # 防止点击后界面来不及刷新
            sleep(1.5)
        # 关闭单个任务的追踪界面
        self.ui_click_until_smt_disappear(self.I_UI_BACK_RED, stop=self.I_WQ_TRACE_ONE_CHECK_OPENED,
                                          interval=1.5)

    def execute_mission(self, ocr, num_want: int, num_challenge: int):
        """

        :param ocr: 要点击的 文字
        :param num_want: 一共要打败的怪物数量
        :param num_challenge: 现在有的挑战卷数量
        :return:
        """
        OCR_WQ_TYPE = [self.O_WQ_TYPE_1, self.O_WQ_TYPE_2, self.O_WQ_TYPE_3, self.O_WQ_TYPE_4]
        OCR_WQ_INFO = [self.O_WQ_INFO_1, self.O_WQ_INFO_2, self.O_WQ_INFO_3, self.O_WQ_INFO_4]
        GOTO_BUTTON = [self.I_GOTO_1, self.I_GOTO_2, self.I_GOTO_3, self.I_GOTO_4]
        name_funcs: dict = {
            '挑戰': self.challenge,
            '探索': self.explore,
            '秘聞': self.secret
        }
        
        cfg_unwanted = (self.config.model.wanted_quests.additional_config.unwanted_destination_names or '').strip()
        unwanted_destination_names = set(filter(None, (s.strip() for s in cfg_unwanted.split(',')))) if cfg_unwanted else set()
        
        def extract_info(index: int) -> tuple or None:
            """
            提取每一个地点的信息
            :param index: 从零开始
            :return:
            (type, destination, number, goto_button, func)
            (类型, 地点层级，可以打败的数量，前往按钮, func)
            类型： 挑战0, 秘闻1， 探索2
            """
            layer_limit = {
                # 低层不限制
                # "壹", "贰", "叁", "肆", "伍", "陆",
                "柒", "染", "捌", "玖", "拾", "番外"
            }
            if self.config.model.wanted_quests.additional_config.skip_high_level == False:
                # clear layer_limit as  "番外"
                layer_limit = {
                    "外", "番外"
                }
            # ,荒川之怒·壹，4，前往按钮，function
            result = [-1, '', -1, GOTO_BUTTON[index], self.challenge, '']
            type_wq = OCR_WQ_TYPE[index].ocr(self.device.image)
            info_wq_1 = OCR_WQ_INFO[index].ocr(self.device.image)
            info_wq_1 = info_wq_1.replace('：', ':').replace('（', '(').replace('）', ')')
            info_wq_1 = info_wq_1.replace('：', ':')
            # 正規化：全形括號/冒號→半形，避免 OCR 樣式差異
            info_norm = (info_wq_1
                         .replace('（', '(')
                         .replace('）', ')')
                         .replace('：', ':'))
            # 兼容兩種常見樣式：
            # 1) ……(数量: 3)
            # 2) ……(…量: 3)   （你的原版用「量:」）
            match = (re.match(r"^(.*?)[(].*?数量:\s*(\d+)[)]", info_norm)
                     or re.match(r"^(.*?)[(].*?量:\s*(\d+)[)]", info_norm))
            if not match:
                return None
            wq_destination = match.group(1)
            wq_number = int(match.group(2))
            # 跳过高层秘闻
            if wq_destination[-1] in layer_limit:
                logger.warning('This secret layer is too high')
                return None
            # EXAMPLE wq_destination = "寮寧奇緣·染" unwanted_destination_names = {"奇緣", "世界"}
            if any(u in wq_destination for u in unwanted_destination_names):
                logger.warning(f'unwanted destination {wq_destination}')
                return None
            result[1] = wq_destination
            result[2] = wq_number
            order_list = self.config.model.wanted_quests.wanted_quests_config.battle_priority
            order_list = order_list.replace('战', '戰').replace('闻', '聞')    # 以前預設值是簡中 為了避免舊版的人錯誤 這裡做相容性轉換
            order_list = order_list.replace(' ', '').replace('\n', '')
            order_list: list = re.split(r'>', order_list)
            result[0] = order_list.index(type_wq) if type_wq in order_list else -1
            result[4] = name_funcs.get(type_wq, lambda: logger.warning('No task can be challenged'))
            result[5] = type_wq
            logger.info(f'[Wanted Quests] type: {type_wq} destination: {wq_destination} number: {wq_number} ')
            return tuple(result) if result[0] != -1 else None

        logger.hr('Start wanted quests')
        while 1:
            self.screenshot()
            if self.appear(self.I_GOTO_1):
                logger.info('Trace page detected, stop clicking wanted entry')
                break
            if self.appear(self.I_TRACE_DISABLE) and self.untrace_if_self_done():
                return False
            if not self.is_wq_remained():
                logger.warning('is_wq_remained=False before trace page appears, stop clicking wanted entry')
                break
            # 追踪页弹出有动画, 间隔太短会在弹出后再点一次入口把追踪页关掉
            if self.click(ocr, interval=3):
                logger.info('Clicked wanted entry, waiting for trace page')
                continue
        if not self.appear(self.I_GOTO_1):
            # 如果没有出现 '前往'按钮， 那就是这个可能是神秘任务但是没有解锁
            logger.warning('This is a secret mission but not unlock')
            self.ui_click(self.I_TRACE_TRUE, self.I_TRACE_FALSE)
            return False
        # 跳过不想打的
        monster_name = self.O_WQ_MONSTER_TYPE.detect_text(self.device.image)
        if monster_name in self.unwanted_boss_name_list:
            #
            logger.warning(f'unwanted {monster_name}')
            self.ui_click(self.I_TRACE_TRUE, self.I_TRACE_FALSE)
            return False

        info_wq_list = []
        for i in range(4):
            info_wq = extract_info(i)
            if info_wq:
                info_wq_list.append(info_wq)
        info_wq_list = [item for item in info_wq_list if item not in self.want_strategy_excluding]
        if not info_wq_list:
            logger.warning('No wanted quests can be challenged')
            self.ui_click(self.I_TRACE_TRUE, self.I_TRACE_FALSE)
            return False
        # sort
        info_wq_list.sort(key=lambda x: x[0])
        def norm(t: str) -> str:
            return t.replace('闻', '聞').replace('战', '戰')

        filtered = [x for x in info_wq_list if norm(x[5]) in ('秘聞', '挑戰') and x[2] >= 3]
        if filtered:
            info_wq_list = filtered
        best_type, destination, once_number, goto_button, func, _ = info_wq_list[0]
        do_number = 1 if once_number >= num_want else num_want // once_number + (1 if num_want % once_number > 0 else 0)
        try:
            func(goto_button, do_number)
        except ExploreWantedBoss:
            logger.warning('The extreme case. The quest only needs to challenge one final boss, so skip it')
            self.want_strategy_excluding.append(info_wq_list[0])

    def challenge(self, goto_btn, num):
        self.ui_click(goto_btn, self.I_WQC_FIRE)
        self.ui_click(self.I_WQC_UNLOCK, self.I_WQC_LOCK)
        self.ui_click_until_disappear(self.I_WQC_FIRE)
        # 锁定阵容进入战斗
        wq_config = GeneralBattleConfig(lock_team_enable=True)
        self.run_general_battle(config=wq_config)
        self.wait_until_appear(self.I_WQC_FIRE, wait_time=4)
        # 关闭 挑战界面
        while 1:
            self.screenshot()
            if self.appear(self.I_CHECK_EXPLORATION):
                break
            if self.appear_then_click(self.I_UI_BACK_YELLOW, interval=1.5):
                continue

    def secret(self, goto, num=1):
        self.ui_click(goto, self.I_WQSE_FIRE)
        for i in range(num):
            # Add workaround if fight is same as week secret it will show diff fire I_SE_FIRE
            while True:
                self.screenshot()
                if self.appear(self.I_SE_FIRE):
                    logger.info('find week secret, return to explore')
                    break
                if self.appear(self.I_WQSE_FIRE):
                    # 找到正常祕聞 FIRE，繼續後續流程
                    break
            if self.appear(self.I_SE_FIRE):
                logger.info('find week secret, return to explore')
                break
            self.wait_until_appear(self.I_WQSE_FIRE)
            # self.ui_click_until_disappear(self.I_WQSE_FIRE)
            # 又臭又长的对话针的是服了这个网易
            click_count = 0
            while 1:
                self.screenshot()
                if not self.appear(self.I_UI_BACK_RED, threshold=0.7):
                    break
                if self.appear_then_click(self.I_WQSE_FIRE, interval=1):
                    continue
                if self.appear(self.I_UI_BACK_RED, threshold=0.7) and not self.appear(self.I_WQSE_FIRE):
                    self.click(self.C_SECRET_CHAT, interval=0.8)
                    click_count += 1
                    if click_count >= 6:
                        logger.warning('Secret mission chat too long, force to close')
                        click_count = 0
                        self.device.click_record_clear()
                    continue
            success = self.run_general_battle(self.battle_config)
        while 1:
            self.screenshot()
            if self.appear(self.I_CHECK_SECRET_ZONES):
                break
            if self.appear_then_click(self.I_UI_BACK_RED, interval=1):
                continue
            if self.appear_then_click(self.I_UI_BACK_BLUE, interval=1.5):
                continue
        self.ui_get_current_page()
        self.ui_goto(page_exploration)
        self.wait_until_stable(self.I_CHECK_EXPLORATION)
        logger.info('Secret mission finished')

    def invite_random(self, add_button: RuleImage):
        self.screenshot()
        if not self.appear(add_button):
            return False
        self.ui_click(add_button, self.I_WQ_INVITE_ENSURE, interval=2.5)
        logger.info('enter invite form')
        self.screenshot()
        invite_random_friend_ocr = {
            'button': str(add_button),
            'column_1': self.O_WQ_INVITE_COLUMN_1.ocr(self.device.image),
            'column_2': self.O_WQ_INVITE_COLUMN_2.ocr(self.device.image),
        }
        records = getattr(self, 'invite_random_friend_ocr_records', None)
        if records is None:
            self.invite_random_friend_ocr_records = []
        self.invite_random_friend_ocr_records.append(invite_random_friend_ocr)
        logger.info('invite random friend ocr: %s', invite_random_friend_ocr)
        sleep(1)
        self.click(self.I_WQ_FRIEND_1)
        sleep(0.4)
        self.click(self.I_WQ_FRIEND_2)
        sleep(0.4)
        self.click(self.I_WQ_FRIEND_3)
        sleep(0.4)
        self.click(self.I_WQ_FRIEND_4)
        sleep(0.4)
        self.click(self.I_WQ_FRIEND_5)
        sleep(0.2)
        self.screenshot()
        if not self.appear(self.I_SELECTED):
            logger.warning('No friend selected')
            return False
        self.ui_click_until_disappear(self.I_INVITE_ENSURE)
        sleep(0.5)
        return True

    def invite_five(self):
        """
        邀请好友，默认点五个
        :return:
        """

        logger.hr('Invite friends')
        self.invite_random(self.I_WQ_INVITE_1)
        self.invite_random(self.I_WQ_INVITE_2)
        self.invite_random(self.I_WQ_INVITE_3)

    def all_cooperation_invite(self, name_all: str = None):
        """
            所有的协作任务依次邀请
            如果配置了只完成协作任务 还会将该任务设置为追踪
        @return:

        """
        # TODO this not handle if INVITE_1 not exists but INVITE_2 or 3 exists
        self.screenshot()
        if not self.appear(self.I_WQ_INVITE_1):
            return False

        ret = self.get_cooperation_info()
        if len(ret) == 0:
            logger.info("no Cooperation found")
            return False
        typeMask = 15
        typeMask = CooperationSelectMask[(self.get_config()).cooperation_type.value]
        specific_name_retry_limit = 3
        for item in ret:
            # 该任务是需要邀请的任务类型
            if not (item['type'] & typeMask):
                # BUG 存在多个协作任务时,邀请完第一个协作任务对方接受后,未邀请的任务位置无法确定(缺少信息)
                # 例如 按顺序存在 abc 3个协作任务,邀请完a,好友接受后,这三个任务在界面上的顺序变化,abc 还是bca
                # 如果顺序不变 则应该没有问题
                logger.info("cooperationType %s But needed Type %s ,Skipped", item['type'], typeMask)
                break
            '''
               尝试5次 如果邀请失败 等待20s 重新尝试
               阴阳师BUG: 好友明明在线 但邀请界面找不到该好友(好友未接受任何协作任务的情况下)
           '''
            index = 0
            item['inviteResult'] = False
            if name_all is None:
                name = self.get_invite_vip_name(item['type'])
            else:
                name = name_all
            logger.warning("find cooperationType %s ,start invite %s", item['type'], name)
            while index < 5:
                if name and index >= specific_name_retry_limit:
                    logger.warning("friend %s not found after %d attempts, fallback to random invite",
                                   name, specific_name_retry_limit)
                    name = None
                if self.cooperation_invite(item['inviteBtn'], name):
                    item['inviteResult'] = True
                    index = 5
                    continue
                if name:
                    logger.info("%s not found,Wait 20s,%d invitations left", name, 5 - index - 1)
                else:
                    logger.info("random invite failed,Wait 20s,%d invitations left", 5 - index - 1)
                index += 1
                sleep(20) if index < 5 else sleep(0)
                # NOTE 等待过程如果出现协作邀请 将会卡住 为了防止卡住
                self.screenshot()
            # 邀请追踪一起吧,只有邀请成功才追踪
            if item['inviteResult']:
                self.invite_success_callback(item['type'], name)
                if (self.get_config()).cooperation_only:
                    logger.info("start trace_one")
                    self.trace_one(item['inviteBtn'])
        return ret

    def cooperation_invite(self, btn: RuleImage, name: str = None):
        """
            单个协作任务邀请
        @param btn:
        @param name:
        @return:
        """
        if not name:
            return self.invite_random(btn)

        self.ui_click(btn, stop=self.I_WQ_INVITE_ENSURE, interval=2.5)

        # 选人
        self.O_WQ_INVITE_COLUMN_1.keyword = name
        self.O_WQ_INVITE_COLUMN_2.keyword = name

        find = False
        for i in range(2):
            self.wait_until_appear(self.I_WQ_INVITE_FRIEND_LIST_APPEAR, wait_time=4)
            self.screenshot()
            in_col_1 = self.ocr_appear_click(self.O_WQ_INVITE_COLUMN_1)
            in_col_2 = self.ocr_appear_click(self.O_WQ_INVITE_COLUMN_2)
            find = in_col_2 or in_col_1
            if find:
                self.wait_until_appear(self.I_WQ_INVITE_SELECTED, wait_time=2)
                self.screenshot()
                if self.appear(self.I_WQ_INVITE_SELECTED):
                    logger.info("friend found and selected")
                    break
                # TODO OCR识别到文字 但是没有选中 尝试重新选择  (选择好友时,弹出协作邀请导致选择好友失败)
            # 检测跨服好友按钮是否高亮
            switched = False
            for _ in range(3):
                self.screenshot()
                if self.appear_highlight(self.I_WQ_INVITE_DIFF_SVR_HIGHLIGHT):
                    switched = True
                    break
                self.click(self.I_WQ_INVITE_DIFF_SVR)
                sleep(0.3)
            if not switched:
                logger.warning("failed to highlight diff server tab, continue with current friend list")
            # 等待好友列表加载
            self.wait_until_appear(self.I_WQ_INVITE_DIFF_SVR_HIGHLIGHT, wait_time=4)
        # 没有找到需要邀请的人,改为随机邀请，避免任务因指定好友不在列表而失败
        if not find:
            logger.warning("friend %s not found, fallback to random invite", name)
            self.screenshot()
            self.ui_click_until_disappear(self.I_WQ_INVITE_CANCEL, interval=1.5)
            return self.invite_random(btn)
        #
        self.ui_click_until_disappear(self.I_WQ_INVITE_ENSURE, interval=1)
        return True

    def get_cooperation_info(self) -> List:
        """
            获取协作任务详情
        @return: 协作任务类型与邀请按钮
        """
        self.screenshot()
        retList = []
        i = 0
        for index in range(3):
            btn = self.__getattribute__("I_WQ_INVITE_" + str(index + 1))
            if not self.appear(btn):
                break
            if self.appear(self.__getattribute__("I_WQ_COOPERATION_TYPE_JADE_" + str(index + 1))):
                retList.append({'type': CooperationType.Jade, 'inviteBtn': btn})
                continue
            if self.appear(self.__getattribute__("I_WQ_COOPERATION_TYPE_DOG_FOOD_" + str(index + 1))):
                retList.append({'type': CooperationType.Food, 'inviteBtn': btn})
                continue
            if self.appear(self.__getattribute__("I_WQ_COOPERATION_TYPE_CAT_FOOD_" + str(index + 1))):
                retList.append({'type': CooperationType.Food, 'inviteBtn': btn})
                continue
            if self.appear(self.__getattribute__("I_WQ_COOPERATION_TYPE_SUSHI_" + str(index + 1))):
                retList.append({'type': CooperationType.Sushi, 'inviteBtn': btn})
                continue
            # NOTE 因为食物协作里面也有金币奖励 ,所以判断金币协作放在最后面
            if self.appear(self.__getattribute__("I_WQ_COOPERATION_TYPE_GOLD_" + str(index + 1))):
                retList.append({'type': CooperationType.Gold, 'inviteBtn': btn})
                continue
        logger.info(f"get cooperation size {len(retList)}")
        return retList

    def battle_wait(self, random_click_swipt_enable: bool) -> bool:
        # 重写
        self.device.stuck_record_add('BATTLE_STATUS_S')
        self.device.click_record_clear()
        # 战斗过程 随机点击和滑动 防封
        logger.info("Start battle process WantedQuests")
        while 1:
            self.screenshot()
            if self.appear(self.I_SE_BATTLE_WIN):
                logger.info('Win battle')
                self.ui_click_until_disappear(self.I_SE_BATTLE_WIN, interval=2)
                return True
            if self.appear(self.I_WIN):
                logger.info('Win battle')
                self.ui_click_until_disappear(self.I_WIN, interval=2)
                # for wanted quests it must end with self.I_REWARD
                continue
            if self.appear(self.I_REWARD):
                logger.info('Win battle')
                self.ui_click_until_disappear(self.I_REWARD)
                return True
            if self.appear(self.I_FALSE):
                logger.warning('False battle')
                self.ui_click_until_disappear(self.I_FALSE)
                return False

    # 使用平均亮度检测是否一致
    def appear_highlight(self, rule_image: RuleImage):
        def compute_region_brightness(img, top_left, width, height):
            """
            计算目标区域的平均亮度 (灰度图的平均值)
            :param img: 目标图像
            :param top_left: 匹配区域的左上角坐标
            :param width: 模板宽度
            :param height: 模板高度
            :return: 区域亮度均值
            """
            # 裁剪出匹配区域
            region = img[top_left[1]:top_left[1] + height, top_left[0]:top_left[0] + width]
            # 转为灰度图
            gray_region = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
            # 计算灰度均值
            return gray_region.mean()

        src = rule_image.corp(self.device.image)
        template = rule_image.image
        result = cv2.matchTemplate(src, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        brightness_src = compute_region_brightness(src, max_loc, template.shape[1], template.shape[0])
        brightness_template = compute_region_brightness(template, (0, 0), template.shape[1], template.shape[0])

        if max_val > rule_image.threshold and (brightness_src >= brightness_template * rule_image.threshold) and (
                brightness_src <= brightness_template * (2 - rule_image.threshold)):
            rule_image.roi_front[0] = max_loc[0] + rule_image.roi_back[0]
            rule_image.roi_front[1] = max_loc[1] + rule_image.roi_back[1]
            return True
        return False

    @cached_property
    def special_main(self) -> bool:
        # 特殊的庭院需要点一下，左边然后才能找到图标
        main_type = self.config.global_game.costume_config.costume_main_type
        if main_type == MainType.COSTUME_MAIN_3:
            return True
        return False

    def get_config(self):
        return self.config.wanted_quests.wanted_quests_config

    def need_invite_vip(self):
        return bool(self.get_config().invite_friend_name)

    def get_invite_vip_name(self, ctype: CooperationType):
        return self.get_config().invite_friend_name

    def invite_success_callback(self, ctype: CooperationType, name):
        """
           邀请成功回调
        @param ctype:
        @type ctype:
        @param name:
        @type name:
        """

        return True

    def process_ocr(self, txt):
        def detect_spliter(txt):
            index = txt.find('/')
            if index != -1:
                return index
            # 由于斜杠'/'经常被误识别为'7',且悬赏封印悬赏怪物总数没有与‘7’相关的数字
            reg = re.compile(r'^(\d+)([7/])(\d+)$')
            match = reg.match(txt)
            if match:
                return match.start(2)
            return -1

        index = detect_spliter(txt)
        if index < 0:
            return 0, 0, 0
        return int(txt[:index]), 1, int(txt[index + 1:])

    def txt_ocr_appear(self, ocr_item: RuleOcr, reg, img):
        res = ocr_item.ocr(img)
        regex = re.compile(reg)
        ismatch = regex.match(res)
        return ismatch is not None

    def find_wq(self, img):
        def calc_xywh(box):
            rec_x, rec_y, rec_w, rec_h = box[0, 0], box[0, 1], box[1, 0] - box[0, 0], box[2, 1] - box[0, 1]
            x = rec_x + self.O_WQ_TEXT_ALL.roi[0]
            y = rec_y + self.O_WQ_TEXT_ALL.roi[1]
            w = rec_w
            h = rec_h
            return [x, y, w, h]

        res_list = self.O_WQ_TEXT_ALL.detect_and_ocr(img)
        import re
        reg_time = re.compile(r'^([01]?[0-9]|2[0-3]):([0-5]?[0-9]):?([0-5]?[0-9])?$')
        reg_fengyin = re.compile(r'.*[封|野]印.*')
        # 由于斜杠'/'经常被误识别为'7',且悬赏封印悬赏怪物总数没有与‘7’相关的数字
        reg_progress = re.compile(r'^(\d+)([7/])(\d+)$')
        # 没有检测到斜杠，符合格式：前N位与后N位相同,表示已完成
        reg_XX = re.compile(r'^(\d+)\1$')
        # 过滤掉协或者未知悬赏等其他无用字符
        reg_other = re.compile(r'[?？协边]')
        completed_only = False
        garbled_reward_area = None  # 因完成动画OCR乱码导致的 数字+特殊符号 出现在 懸賞封印 之前的位置
        logger.info(f'find_wq: total detected items={len(res_list)}')
        for index, res in enumerate(res_list):
            logger.info(f'find_wq [item {index}]: text={res.ocr_text!r} box={res.box}')
            if reg_fengyin.match(res.ocr_text):
                continue
            if reg_time.match(res.ocr_text):
                continue
            if reg_other.search(res.ocr_text):
                continue
            if (match := reg_progress.match(res.ocr_text)):
                spliter_index = match.start(2)
                xywh = calc_xywh(res.box)
                self.O_WQ_TEXT_ALL.area = xywh
                cu, re, total = int(res.ocr_text[:spliter_index]), 1, int(res.ocr_text[spliter_index + 1:])
                logger.info(f'Matched: {res.ocr_text}')
                # 识别结果规范性检查
                if total > 14:
                    logger.warning("Total number of wanted quests is greater than 14")
                    total = total % 10
                if cu > total:
                    logger.warning('Current number of wanted quests is greater than total number')
                    cu = cu // 10
                if cu == total:
                    # 该任务已完成，一般是悬赏任务，邀请人没有做导致的
                    completed_only = True
                    continue
                return cu, re, total, xywh
            # 例如：1414 66 1212
            if reg_XX.match(res.ocr_text):
                continue
            # 当前token未匹配，下一个是懸賞封印：可能是完成动画的OCR乱码（如 '12)' '12中'），记录位置供后续尝试领取奖励
            next_index = index + 1
            if next_index < len(res_list) and reg_fengyin.match(res_list[next_index].ocr_text):
                if garbled_reward_area is None:
                    logger.info(f'find_wq garbled-before-fengyin: text={res.ocr_text!r}, next={res_list[next_index].ocr_text!r}')
                    garbled_reward_area = calc_xywh(res_list[next_index].box)
                continue
            # 什么都没匹配上，判断上一个识别结果如果为悬赏封印，那么认为该识别结果错误
            last_index = (index - 1) if index > 0 else 0
            if reg_fengyin.match(res_list[last_index].ocr_text):
                logger.warning('find_wq fallback hit: progress OCR missing, current OCR text not recognized')
                logger.info(f'find_wq fallback detail: last_text={res_list[last_index].ocr_text}, current_text={res.ocr_text}')
                # 不应该硬扣假的进度，而是继续扫描或返回-1
                continue

        if garbled_reward_area:
            return -3, -3, -3, garbled_reward_area
        if completed_only:
            return -2, -2, -2, [0, 0, 0, 0]
        return -1, -1, -1, [0, 0, 0, 0]

    def is_wq_remained(self):
        # 检测是否还存在任务; 刚进探索页的过渡画面 OCR 会空, 重截图再判几次避免提前放弃
        if self.appear(self.O_WQ_WANTED):
            return True
        for _ in range(3):
            sleep(1)
            self.screenshot()
            if self.appear(self.O_WQ_WANTED):
                return True
        return False

    def untrace_if_self_done(self) -> bool:
        """
        追踪详情页里"自己"那行进度已满(好友那行不算), 点取消追踪
        :return: 已点取消追踪返回 True
        """
        roi = (640, 160, 520, 230)  # 详情页右侧的进度区, 面板/探索页读不到"己"字
        rule = RuleOcr(roi=roi, area=roi, mode='Full', method='Default', keyword='', name='wq_detail_progress')
        texts = [item.ocr_text for item in rule.detect_and_ocr(self.device.image)]
        for index, text in enumerate(texts):
            if '己' not in text and '已' not in text:
                continue
            # 进度在"自己"这行之后紧跟着的第一个 n/m
            for follow in texts[index + 1:index + 3]:
                match = re.match(r'^(\d+)/(\d+)$', follow.strip())
                if match:
                    if int(match.group(1)) >= int(match.group(2)) > 0:
                        logger.info(f'Self progress {follow} done, cancel trace')
                        self.ui_click_until_disappear(self.I_TRACE_DISABLE, interval=1.5)
                        return True
                    return False
        return False

    def untrace_all_when_done(self):
        """
        自己这边的悬赏都打完了, 回庭院开悬赏面板, 追踪还开着就点取消追踪; 失败不影响任务结束
        """
        try:
            self.ui_get_current_page()
            self.ui_goto(page_main)
            timer = Timer(20).start()
            while 1:
                self.screenshot()
                if self.appear(self.I_TRACE_ENABLE):
                    logger.info('Trace already off')
                    break
                if self.appear(self.I_TRACE_DISABLE):
                    logger.info('Cancel trace')
                    self.ui_click_until_disappear(self.I_TRACE_DISABLE, interval=1.5)
                    break
                if self.appear_then_click(self.I_WQ_SEAL, interval=1):
                    continue
                if self.appear_then_click(self.I_WQ_DONE, interval=1):
                    continue
                if timer.reached():
                    logger.warning('Cannot find trace button, skip cancel trace')
                    break
            self.ui_click_until_disappear(self.I_UI_BACK_RED)
        except Exception as e:
            logger.warning(f'Cancel trace failed: {e}')



if __name__ == '__main__':
    from module.config.config import Config
    from module.device.device import Device
    import re

    c = Config('oas1')
    d = Device(c)
    t = ScriptTask(c, d)
    # import cv2
    #
    # img = cv2.imread(r'E:\2.png')
    # img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    #
    # res = t.find_wq(img)

    t.run()
