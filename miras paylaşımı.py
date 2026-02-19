"""
Python ile Miras Bölüştürme Programı 
3 zümre sistemi ile miras dağıtımı yapar. Miktar sabittir (100).
"""
from fractions import Fraction
from typing import Dict, List, Optional, Tuple

class MirasBolusturme:
    """Miras bölüştürme işlemlerini yöneten ana sınıf"""
    
    def __init__(self, toplam_miras: float = 100.0):
        self.toplam_miras = toplam_miras
        self.sonuc = {}
        
    def hesapla(self, es_var_mi: bool = False, cocuklar: List[Dict] = None, 
                anne_hayatta_mi: bool = False, baba_hayatta_mi: bool = False, 
                kardesler: List[Dict] = None, anneanne_hayatta_mi: bool = False, 
                dede_anne_tarafi_hayatta_mi: bool = False, dayi_teyzeler_anne_tarafi: List[Dict] = None, 
                babaanne_hayatta_mi: bool = False, buyukbaba_baba_tarafi_hayatta_mi: bool = False, 
                amca_halalar_baba_tarafi: List[Dict] = None, **kwargs) -> Dict:
        
        # 1. Zümre kontrolü
        if cocuklar and len(cocuklar) > 0:
            return self._hesapla_1_zumre(es_var_mi, cocuklar)
        
        # 2. Zümre kontrolü
        if anne_hayatta_mi or baba_hayatta_mi or (kardesler and len(kardesler) > 0):
            return self._hesapla_2_zumre(es_var_mi, anne_hayatta_mi, baba_hayatta_mi, kardesler)
        
        # 3. Zümre kontrolü
        if (anneanne_hayatta_mi or dede_anne_tarafi_hayatta_mi or (dayi_teyzeler_anne_tarafi and len(dayi_teyzeler_anne_tarafi) > 0) or
            babaanne_hayatta_mi or buyukbaba_baba_tarafi_hayatta_mi or (amca_halalar_baba_tarafi and len(amca_halalar_baba_tarafi) > 0)):
            return self._hesapla_3_zumre_gelismis(es_var_mi, anneanne_hayatta_mi, dede_anne_tarafi_hayatta_mi,
                                                    dayi_teyzeler_anne_tarafi, babaanne_hayatta_mi, 
                                                    buyukbaba_baba_tarafi_hayatta_mi, amca_halalar_baba_tarafi)
        
        # Kimse yoksa devlete kalır
        self.sonuc["devlet"] = self.toplam_miras
        return self.sonuc
    
    # ZÜMRE HESAPLAMA METOTLARI 

    def _hesapla_1_zumre(self, es_var_mi: bool, cocuklar: List[Dict]) -> Dict:
        # Eş payı: 1/4
        es_payi = Fraction(1, 4) if es_var_mi else Fraction(0)
        zumre_payi = Fraction(1) - es_payi
        
        if es_var_mi: self.sonuc["es"] = float(es_payi * self.toplam_miras)
        
        cocuk_payi = zumre_payi / len(cocuklar)
        
        for i, cocuk in enumerate(cocuklar):
            if cocuk.get("hayatta", True):
                self.sonuc[f"cocuk_{i+1}"] = float(cocuk_payi * self.toplam_miras)
            else:
                # Temsil: Torunlara payın geçmesi
                torunlar = cocuk.get("cocuklari", [])
                if torunlar:
                    torun_payi = cocuk_payi / len(torunlar)
                    for j, torun in enumerate(torunlar):
                        if torun.get("hayatta", True):
                            self.sonuc[f"torun_{i+1}_{j+1}"] = float(torun_payi * self.toplam_miras)
        return self.sonuc
    
    def _hesapla_2_zumre(self, es_var_mi: bool, anne_hayatta_mi: bool, baba_hayatta_mi: bool, kardesler: List[Dict] = None) -> Dict:
        # Eş payı: 2/4 (1/2)
        es_payi = Fraction(2, 4) if es_var_mi else Fraction(0)
        zumre_payi = Fraction(1) - es_payi # Zumre payı 1/2
        
        if es_var_mi: self.sonuc["es"] = float(es_payi * self.toplam_miras)
        
        ebeveyn_payi = zumre_payi / 2 # Anne 1/4, Baba 1/4
        
        if anne_hayatta_mi: self.sonuc["anne"] = float(ebeveyn_payi * self.toplam_miras)
        if baba_hayatta_mi: self.sonuc["baba"] = float(ebeveyn_payi * self.toplam_miras)
        
        # Kardeşler mirasçıysa (Ebeveynlerden biri veya ikisi ölmüşse)
        if not (anne_hayatta_mi and baba_hayatta_mi) and kardesler:
            ana_pay = Fraction(0)
            if not anne_hayatta_mi and baba_hayatta_mi: ana_pay = ebeveyn_payi
            elif anne_hayatta_mi and not baba_hayatta_mi: ana_pay = ebeveyn_payi
            elif not anne_hayatta_mi and not baba_hayatta_mi: ana_pay = zumre_payi # Toplam 1/2
            
            kardes_payi = ana_pay / len(kardesler)
            for i, kardes in enumerate(kardesler):
                if kardes.get("hayatta", True):
                    self.sonuc[f"kardes_{i+1}"] = float(kardes_payi * self.toplam_miras)
                else:
                    # Temsil: Yeğenlere payın geçmesi
                    cocuklar = kardes.get("cocuklari", [])
                    if cocuklar:
                        cocuk_payi = kardes_payi / len(cocuklar)
                        for j, cocuk in enumerate(cocuklar):
                            if cocuk.get("hayatta", True):
                                self.sonuc[f"kardes_{i+1}_cocuk_{j+1}"] = float(cocuk_payi * self.toplam_miras)
        
        return self.sonuc

    # 3. Zümre hesaplaması 
    def _hesapla_3_zumre_gelismis(self, es_var_mi: bool, anneanne_hayatta_mi: bool, dede_anne_tarafi_hayatta_mi: bool,
                        dayi_teyzeler_anne_tarafi: List[Dict] = None, babaanne_hayatta_mi: bool = False, 
                        buyukbaba_baba_tarafi_hayatta_mi: bool = False, amca_halalar_baba_tarafi: List[Dict] = None) -> Dict:
        
        # DÜZELTME: Eş payı 3/4 olmalıdır.
        es_payi = Fraction(3, 4) if es_var_mi else Fraction(0)
        zumre_payi = Fraction(1) - es_payi # Zumre payı 1/4
        if es_var_mi: self.sonuc["es"] = float(es_payi * self.toplam_miras)

        # Hangi tarafta mirasçı olduğunu belirleme
        has_anne_heir = (anneanne_hayatta_mi or dede_anne_tarafi_hayatta_mi or 
                         (dayi_teyzeler_anne_tarafi and len(dayi_teyzeler_anne_tarafi) > 0))
        has_baba_heir = (babaanne_hayatta_mi or buyukbaba_baba_tarafi_hayatta_mi or
                         (amca_halalar_baba_tarafi and len(amca_halalar_baba_tarafi) > 0))
        
        # Taraf sistemi: Sadece tek tarafta mirasçı varsa
        if has_anne_heir and not has_baba_heir:
            anne_tarafi_payi = zumre_payi
            baba_tarafi_payi = Fraction(0)
        elif has_baba_heir and not has_anne_heir:
            anne_tarafi_payi = Fraction(0)
            baba_tarafi_payi = zumre_payi
        else: # Her iki tarafta mirasçı varsa (veya her ikisinde yoksa)
            anne_tarafi_payi = zumre_payi / 2 # Toplam mirasın 1/8'i
            baba_tarafi_payi = zumre_payi / 2 # Toplam mirasın 1/8'i
        
        
        # ANNE TARAFI HESAPLAMASI (Anneanne ve Dede'ye eşit pay)
        bb_a_t_sayisi = sum([anneanne_hayatta_mi, dede_anne_tarafi_hayatta_mi])
        bb_a_t_payi = anne_tarafi_payi / 2 if bb_a_t_sayisi > 0 else Fraction(0)
        
        if anneanne_hayatta_mi: self.sonuc["anneanne"] = float(bb_a_t_payi * self.toplam_miras)
        if dede_anne_tarafi_hayatta_mi: self.sonuc["dede_anne_tarafi"] = float(bb_a_t_payi * self.toplam_miras)
        
        # Anne tarafı altsoyu (Dayı/Teyze)
        if not (anneanne_hayatta_mi and dede_anne_tarafi_hayatta_mi) and dayi_teyzeler_anne_tarafi:
            # Büyük ebeveynlerden birinin payı altsoya geçer
            ana_pay = anne_tarafi_payi if not bb_a_t_sayisi else bb_a_t_payi
            dt_payi = ana_pay / len(dayi_teyzeler_anne_tarafi)
            for i, dt in enumerate(dayi_teyzeler_anne_tarafi):
                if dt.get("hayatta", True): self.sonuc[f"dayi_teyze_anne_tarafi_{i+1}"] = float(dt_payi * self.toplam_miras)
                else:
                    # Temsil: Dayı/Teyze çocuklarına payın geçmesi
                    cocuklar = dt.get("cocuklari", [])
                    if cocuklar:
                        cocuk_payi = dt_payi / len(cocuklar)
                        for j, cocuk in enumerate(cocuklar):
                            if cocuk.get("hayatta", True): self.sonuc[f"dayi_teyze_anne_tarafi_{i+1}_cocuk_{j+1}"] = float(cocuk_payi * self.toplam_miras)
        
        # BABA TARAFI HESAPLAMASI (Babaanne ve Büyükbaba'ya eşit pay)
        bb_b_t_sayisi = sum([babaanne_hayatta_mi, buyukbaba_baba_tarafi_hayatta_mi])
        bb_b_t_payi = baba_tarafi_payi / 2 if bb_b_t_sayisi > 0 else Fraction(0)
        
        if babaanne_hayatta_mi: self.sonuc["babaanne"] = float(bb_b_t_payi * self.toplam_miras)
        if buyukbaba_baba_tarafi_hayatta_mi: self.sonuc["buyukbaba_baba_tarafi"] = float(bb_b_t_payi * self.toplam_miras)
        
        # Baba tarafı altsoyu (Amca/Hala)
        if not (babaanne_hayatta_mi and buyukbaba_baba_tarafi_hayatta_mi) and amca_halalar_baba_tarafi:
            # Büyük ebeveynlerden birinin payı altsoya geçer
            ana_pay = baba_tarafi_payi if not bb_b_t_sayisi else bb_b_t_payi
            ah_payi = ana_pay / len(amca_halalar_baba_tarafi)
            for i, ah in enumerate(amca_halalar_baba_tarafi):
                if ah.get("hayatta", True): self.sonuc[f"amca_hala_baba_tarafi_{i+1}"] = float(ah_payi * self.toplam_miras)
                else:
                    # Temsil: Amca/Hala çocuklarına payın geçmesi
                    cocuklar = ah.get("cocuklari", [])
                    if cocuklar:
                        cocuk_payi = ah_payi / len(cocuklar)
                        for j, cocuk in enumerate(cocuklar):
                            if cocuk.get("hayatta", True): self.sonuc[f"amca_hala_baba_tarafi_{i+1}_cocuk_{j+1}"] = float(cocuk_payi * self.toplam_miras)
        
        return self.sonuc
    
    def sonucu_goster(self):
        print("\n" + "="*60)
        print("MİRAS DAĞITIM SONUÇLARI")
        print("="*60)
        toplam = 0
        for kisi, pay in sorted(self.sonuc.items()):
            yuzde = pay
            print(f"{kisi:30s}: {pay:.2f} (≈%{yuzde:.2f})")
            toplam += pay
        print("-"*60)
        print(f"{'TOPLAM':30s}: {toplam:.2f} (≈%{toplam:.2f})")
        print("="*60 + "\n")
        return self.sonuc

def get_altsoy_list(parent_name: str, altsoy_name: str) -> Optional[List[Dict]]:
    """Tekrarlayan altsoy (çocuk, torun, yeğen vb.) girişlerini yönetir."""
    print(f"{parent_name} var mı? (e/h): ", end="")
    user_input = input().lower()
    if user_input != "e": 
        if "var mı" in parent_name:
            print(f"  {parent_name} olmadığı varsayılmıştır.")
        return None
    
    print(f"{parent_name} sayısı: ", end="")
    try:
        count = int(input())
        altsoy_list = []
        for i in range(count):
            print(f"\n{parent_name} {i+1}: 1. Hayatta / 2. Ölmüş ({altsoy_name} var)")
            secim = input("  Seçiminiz (1/2): ")
            
            if secim == "1":
                altsoy_list.append({"hayatta": True})
            elif secim == "2":
                print(f"  Kaç {altsoy_name} var? ", end="")
                try:
                    child_count = int(input())
                    children = [{"hayatta": True} for _ in range(child_count)]
                    altsoy_list.append({"hayatta": False, "cocuklari": children})
                except ValueError: 
                    print("Geçersiz sayı! Hesaplama iptal edildi.")
                    return []
            else: 
                print("Geçersiz seçim! Hesaplama iptal edildi.")
                return []
        return altsoy_list
    except ValueError: 
        print("Geçersiz sayı! Hesaplama iptal edildi.")
        return []

def tam_senaryo_dogrudan_baslat():
    """Tüm senaryo adımlarını menüsüz ve sabit miktar (100) ile başlatır."""
    print("\n" + "="*70)
    print("MİRAS HESAPLAMA - SABİT MİKTAR 100 ")
    print("="*70)
    
    miktar = 100 
    print(f"\nToplam miras miktarı sabit olarak {miktar} kabul edilmiştir.")
    
    print("\nEş var mı? (e/h): ", end="")
    es_var = input().lower() == "e"
    
    # 1. ZÜMRE (ÇOCUKLAR)
    print("\n--- 1. ZÜMRE (ÇOCUKLAR) ---")
    cocuklar = get_altsoy_list("Çocuk", "torun")
    
    if cocuklar and len(cocuklar) > 0:
        miras = MirasBolusturme(toplam_miras=miktar)
        miras.hesapla(es_var_mi=es_var, cocuklar=cocuklar)
        miras.sonucu_goster()
        return

    # 2. ZÜMRE (EBEVEYNLER VE KARDEŞLER)
    print("\n--- 2. ZÜMRE (EBEVEYNLER VE KARDEŞLER) ---")
    print("Anne hayatta mı? (e/h): ", end="")
    anne_hayatta = input().lower() == "e"
    print("Baba hayatta mı? (e/h): ", end="")
    baba_hayatta = input().lower() == "e"
    
    kardesler = None
    if not anne_hayatta or not baba_hayatta:
        kardesler = get_altsoy_list("Kardeş", "çocuğu")
    elif anne_hayatta and baba_hayatta:
        print("Anne ve baba hayatta olduğu için kardeşler mirasçı olamaz.")

    if anne_hayatta or baba_hayatta or (kardesler and len(kardesler) > 0):
        miras = MirasBolusturme(toplam_miras=miktar)
        miras.hesapla(es_var_mi=es_var, anne_hayatta_mi=anne_hayatta, baba_hayatta_mi=baba_hayatta, kardesler=kardesler)
        miras.sonucu_goster()
        return

    # 3. ZÜMRE (BÜYÜKANNE/BÜYÜKBABA VE ALTSOYU)
    print("\n--- 3. ZÜMRE (BÜYÜKANNE/BÜYÜKBABA VE ALTSOYU) ---")
    
    # ANNE TARAFI
    print("\n--- ANNE TARAFI ---")
    print("Anneanne (annenin annesi) hayatta mı? (e/h): ", end="")
    anneanne_hayatta = input().lower() == "e"
    print("Dede (annenin babası) hayatta mı? (e/h): ", end="")
    dede_hayatta = input().lower() == "e"
    dayi_teyzeler = None
    if not anneanne_hayatta or not dede_hayatta:
        dayi_teyzeler = get_altsoy_list("Dayı/Teyze", "çocuğu")
    else:
        print("Anneanne ve dede hayatta olduğu için dayı/teyzeler mirasçı olamaz.")
    
    # BABA TARAFI
    print("\n--- BABA TARAFI ---")
    print("Babaanne (babanın annesi) hayatta mı? (e/h): ", end="")
    babaanne_hayatta = input().lower() == "e"
    print("Büyükbaba (babanın babası) hayatta mı? (e/h): ", end="")
    buyukbaba_hayatta = input().lower() == "e"
    amca_halalar = None
    if not babaanne_hayatta or not buyukbaba_hayatta:
        amca_halalar = get_altsoy_list("Amca/Hala", "çocuğu")
    else:
        print("Babaanne ve büyükbaba hayatta olduğu için amca/halalar mirasçı olamaz.")

    # 3. Zümre Hesaplama ve Sonuç
    has_heirs_in_3rd_degree = (anneanne_hayatta or dede_hayatta or (dayi_teyzeler and len(dayi_teyzeler) > 0) or
        babaanne_hayatta or buyukbaba_hayatta or (amca_halalar and len(amca_halalar) > 0))
    
    if has_heirs_in_3rd_degree:
        miras = MirasBolusturme(toplam_miras=miktar)
        miras.hesapla(es_var_mi=es_var, anneanne_hayatta_mi=anneanne_hayatta, dede_anne_tarafi_hayatta_mi=dede_hayatta,
            dayi_teyzeler_anne_tarafi=dayi_teyzeler, babaanne_hayatta_mi=babaanne_hayatta, 
            buyukbaba_baba_tarafi_hayatta_mi=buyukbaba_hayatta, amca_halalar_baba_tarafi=amca_halalar)
        miras.sonucu_goster()
        return

    # Kimse yoksa devlete kalır
    miras = MirasBolusturme(toplam_miras=miktar)
    miras.hesapla(es_var_mi=es_var)
    miras.sonucu_goster()

# Ana program: Doğrudan hesaplamayı başlatır
if __name__ == "__main__":
    tam_senaryo_dogrudan_baslat()