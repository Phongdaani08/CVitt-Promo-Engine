def calculate_cvitt_system():
    # 1. กำหนดค่าคงที่ (Configuration)
    UNIT_PRICE = 16
    MAX_SETS_PER_BILL = 10  
    
    # ส่วนลดสำหรับสมาชิก ALL Member
    DISCOUNT_4_MEMBER = 10  
    DISCOUNT_2_MEMBER = 4   
    
    # ส่วนลดสำหรับลูกค้าทั่วไป
    DISCOUNT_4_GUEST = 8    
    DISCOUNT_2_GUEST = 3    

    while True:
        print("\n" + "="*40)
        print("    ระบบคิดเงิน C-vitt (ยิ่งซื้อยิ่งลด)    ")
        print("="*40)
        
        # 2. รับค่าจากผู้ใช้
        try:
            is_member_input = input("เป็นสมาชิก ALL Member หรือไม่? (y/n): ").lower()
            is_member = is_member_input == 'y'
            
            qty_promo = int(input("จำนวน C-vitt 'สูตรปกติ': "))
            qty_no_promo = int(input("จำนวน C-vitt 'สูตรยกเว้น' (พลัส/No Sugar): "))
        except ValueError:
            print("\n[Error] กรุณากรอกเฉพาะตัวเลขเท่านั้น!")
            continue

        # 3. ตรรกะการคำนวณ (Business Logic)
        sets_of_4 = qty_promo // 4
        remainder_after_4 = qty_promo % 4
        sets_of_2 = remainder_after_4 // 2
        single_units = remainder_after_4 % 2
        
        # ตรวจสอบเงื่อนไขจำกัด 10 ชุดต่อใบเสร็จ
        total_sets = sets_of_4 + sets_of_2
        if total_sets > MAX_SETS_PER_BILL:
            print(f"\n[!] จำกัดสิทธิ์ 10 ชุด/บิล (ระบบคำนวณส่วนลดให้เฉพาะ 10 ชุดแรก)")
            actual_sets_4 = min(sets_of_4, MAX_SETS_PER_BILL)
            actual_sets_2 = min(sets_of_2, MAX_SETS_PER_BILL - actual_sets_4)
            
            lost_promo_units = qty_promo - (actual_sets_4 * 4 + actual_sets_2 * 2)
            single_units = lost_promo_units
            sets_of_4 = actual_sets_4
            sets_of_2 = actual_sets_2

        # 4. คำนวณส่วนลดตามสถานะสมาชิก
        if is_member:
            discount_amount = (sets_of_4 * DISCOUNT_4_MEMBER) + (sets_of_2 * DISCOUNT_2_MEMBER)
        else:
            discount_amount = (sets_of_4 * DISCOUNT_4_GUEST) + (sets_of_2 * DISCOUNT_2_GUEST)

        # 5. สรุปยอดเงิน
        total_normal_price = (qty_promo + qty_no_promo) * UNIT_PRICE
        final_price = total_normal_price - discount_amount

        # 6. แสดงผลลัพธ์ (ใบเสร็จ)
        print("\n" + "-"*15 + " ใบเสร็จ " + "-"*15)
        print(f"สถานะสมาชิก: {'[ALL Member]' if is_member else '[ทั่วไป]'}")
        print(f"รายการสินค้า:")
        if qty_promo > 0:
            print(f" - C-vitt สูตรปกติ: {qty_promo} ขวด")
            if sets_of_4 > 0: print(f"   (ได้สิทธิ์ลดชุด 4 ชิ้น: {sets_of_4} ชุด)")
            if sets_of_2 > 0: print(f"   (ได้สิทธิ์ลดชุด 2 ชิ้น: {sets_of_2} ชุด)")
        if qty_no_promo > 0:
            print(f" - C-vitt สูตรยกเว้น: {qty_no_promo} ขวด")
        
        print(f"\nราคาปกติรวม: {total_normal_price:>15.2f} บาท")
        print(f"ส่วนลดโปรโมชั่น: -{discount_amount:>14.2f} บาท")
        print(f"ยอดเงินสุทธิ: {final_price:>17.2f} บาท")
        print("-" * 39)
        print(" (วันนี้วันสุดท้ายของโปรโมชั่น 23 ก.พ. 69) ")
        print("="*40)

        # 7. ถามเพื่อทำรายการถัดไป
        next_bill = input("\nต้องการทำรายการบิลถัดไปหรือไม่? (y/n): ").lower()
        if next_bill != 'y':
            print("\nปิดระบบ... ขอบคุณครับพูม!")
            break

# รันระบบ
if __name__ == "__main__":
    calculate_cvitt_system()