# This Python file uses the following encoding: utf-8
# @author runhey
# github https://github.com/runhey
import time

import cv2
import numpy as np

from tasks.GameUi.page import random_click
from typing import Union, Optional

from module.atom.image import RuleImage
from module.atom.ocr import RuleOcr
from module.atom.click import RuleClick
from module.logger import logger
from module.base.timer import Timer

from tasks.base_task import BaseTask
from tasks.Component.Buy.assets import BuyAssets

class Buy(BaseTask, BuyAssets):

    def buy_confirm_click(self) -> Optional[RuleClick]:
        """
        購買彈窗的橘色購買鈕高度會隨說明文字行數、有沒有「自動選擇」列而不同(y 約 483-616)，
        固定範圍會點到勾選框或齒輪。依目前畫面找出按鈕並縮小到按鈕內
        :return: 找不到按鈕(彈窗沒開或已關閉)回傳 None，不要去點固定範圍
        """
        x1, y1, x2, y2 = 545, 460, 735, 660
        hsv = cv2.cvtColor(self.device.image[y1:y2, x1:x2], cv2.COLOR_RGB2HSV)
        mask = cv2.inRange(hsv, (10, 120, 200), (25, 255, 255))
        count, _, stats, _ = cv2.connectedComponentsWithStats(mask)
        best = None
        for i in range(1, count):
            x, y, w, h, area = stats[i]
            if 150 <= w <= 180 and 40 <= h <= 58 and area >= 4000:
                if best is None or area > best[4]:
                    best = (x, y, w, h, area)
        if best is None:
            return None
        x, y, w, h, _ = best
        roi = (x1 + int(x) + 8, y1 + int(y) + 6, int(w) - 16, int(h) - 12)
        return RuleClick(roi_front=roi, roi_back=roi, name=self.C_BUY_MORE.name)

    @staticmethod
    def buy_confirm_closed(button: Optional[RuleClick], missing: Timer) -> bool:
        """
        找不到購買鈕時開始計時，連續找不到超過 missing 的時間，就視為購買彈窗已經關閉
        :param button: buy_confirm_click 的結果
        :param missing: 例如 Timer(6, count=6)
        :return:
        """
        if button is not None:
            missing.clear()
            return False
        missing.start()
        return missing.reached()

    def buy_one(self, start_click: Union[RuleImage, RuleOcr, RuleClick],
                check_image: RuleImage):
        """
        购买一个物品
        :param check_image: 购买确认时候的图片
        :param start_click: 开始点击
        :return:
        """
        try_click_count = 0
        while 1:
            self.screenshot()
            if try_click_count >= 5:
                logger.warning(f'Buy_one failed, try_click_count: {try_click_count}')
                return False

            if self.appear(check_image):
                break

            if isinstance(start_click, RuleImage):
                if self.appear_then_click(start_click, interval=1):
                    try_click_count += 1
                    continue
            elif isinstance(start_click, RuleOcr):
                if self.ocr_appear_click(start_click, interval=1):
                    try_click_count += 1
                    continue
            elif isinstance(start_click, RuleClick):
                if self.click(start_click, interval=1):
                    try_click_count += 1
                    continue
        # TODO: set a timer to timeout while
        buy_one_count = 0
        while 1:
            self.screenshot()

            if self.appear(self.I_BUY_RMB):
                # 用人民币购买的，就取消
                logger.warning('OAS do not support buy with RMB')
                while 1:
                    self.screenshot()
                    if not self.appear(self.I_BUY_RMB):
                        break
                    if self.click(self.C_BUY_CANCEL, interval=1):
                        continue
                return False

            if self.appear(self.I_BUY_SUCCESS):
                self.ui_click_until_smt_disappear(random_click(), self.I_BUY_SUCCESS, interval=0.8)
                logger.info('Get reward success')
                break

            if self.ui_reward_appear_click():
                while 1:
                    self.screenshot()
                    # 等待动画结束
                    if not self.appear(self.I_UI_REWARD, threshold=0.6):
                        logger.info('Get reward success')
                        break
                    # 一直点击
                    if self.ui_reward_appear_click():
                        continue
                break

            if self.click(self.C_BUY_ONE, interval=2.8):
                buy_one_count += 1
                if buy_one_count >= 5:
                    logger.warning(f'Buy_one clicked {buy_one_count} times without reward, treat as success')
                    break
                continue

        return True

    def buy_more(self, start_click: Union[RuleImage, RuleOcr, RuleClick],
                 number: int = None):
        """
        购买多个物品
        :param start_click:
        :param number: 不指定就是拉满
        :return:
        """
        try_click_count = 0
        while 1:
            self.screenshot()

            if self.appear(self.I_BUY_PLUS):
                break
            if try_click_count >= 5:
                logger.warning(f'Buy_more failed, try_click_count: {try_click_count}')
                logger.warning('Close the purchase')
                return

            if isinstance(start_click, RuleImage):
                if self.appear_then_click(start_click, interval=1):
                    try_click_count += 1
                    continue
            elif isinstance(start_click, RuleOcr):
                if self.ocr_appear_click(start_click, interval=1):
                    try_click_count += 1
                    continue
            elif isinstance(start_click, RuleClick):
                if self.click(start_click, interval=1):
                    try_click_count += 1
                    continue
        # 设置购买的数量
        if number is None:
            self.appear_then_click(self.I_BUY_PLUS, interval=0.4)
            time.sleep(0.5)
            self.appear_then_click(self.I_BUY_PLUS, interval=0.4)
        else:
            # 四次截图数字都一样，就可以退出了
            number_record = []
            ocr_timer = Timer(0.8)
            ocr_timer.start()
            while 1:
                self.screenshot()
                if number >10 and self.appear(self.I_BUY_PLUS):
                    self.appear_then_click(self.I_BUY_PLUS, interval=0.4)
                    break
                if self.appear_then_click(self.I_BUY_ADD, interval=0.8):
                    continue

                if not ocr_timer.reached():
                    continue
                ocr_timer.reset()
                current = self.O_BUY_NUMBER.ocr(self.device.image)
                if current >= number:
                    break
                if current == 0:
                    logger.warning(f'OCR current number failed {current}')
                number_record.append(current)
                if len(number_record) >= 4:
                    if number_record[0] == number_record[1] == number_record[2] == number_record[3]:
                        break
                    number_record.pop(0)

        # 购买确认
        missing = Timer(6, count=6)
        click_count = 0
        while 1:
            self.screenshot()

            if self.ui_reward_appear_click():
                time.sleep(0.5)
                while 1:
                    self.screenshot()
                    # 等待动画结束
                    if not self.appear(self.I_UI_REWARD, threshold=0.6):
                        logger.info('Get reward success')
                        break
                    # 一直点击
                    if self.ui_reward_appear_click():
                        continue
                break

            # 如果这个购买已达上限
            if self.appear(self.I_UI_CONFIRM_SAMLL):
                self.ui_click_until_disappear(self.I_UI_CONFIRM_SAMLL, interval=1)
                logger.warning('Buy number limit')
                break

            button = self.buy_confirm_click()
            if self.buy_confirm_closed(button, missing):
                logger.warning('Buy confirm button is gone, the purchase window is closed')
                break
            if self.click(button, interval=2):
                click_count += 1
                if click_count >= 5:
                    logger.warning(f'Buy_more confirm clicked {click_count} times without reward, stop retry')
                    break
                continue

    def buy_check_money(self, target: RuleOcr, minimum: int):
        """
        检查钱是否足够
        :param target:
        :param minimum:
        :return:
        """
        self.screenshot()
        if not isinstance(target, RuleOcr):
            logger.error('Target is not RuleOcr')
            return False
        current = target.ocr(self.device.image)
        if not isinstance(current, int):
            logger.warning('OCR current money failed')
            return False
        if current >= minimum:
            logger.info('Money is enough')
            return True
        logger.info('Money is not enough')
        return False



if __name__ == '__main__':
    from module.config.config import Config
    from module.device.device import Device

    c = Config('oas1')
    d = Device(c)
    t = Buy(c, d)

