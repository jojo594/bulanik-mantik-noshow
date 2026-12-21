% CALISTIR_HEPSI - Butun adimlari sirayla calistirir.
% MATLAB Online'da: bu klasoru ve ../results klasorunu MATLAB Drive'a yukle,
% Current Folder'i bu klasor yap, komut penceresine calistir_hepsi yaz.
v = ver('fuzzy');
if isempty(v)
    error('Fuzzy Logic Toolbox yuklu degil. Home > Add-Ons ile ekle.');
end
fprintf('%s %s\n', v.Name, v.Version);
adim1_sistemi_kur;  pause(1);
adim2_ayse_ornegi;  pause(1);
adim3_sugeno_egit;  pause(1);
adim4_karsilastirma; pause(1);
adim5_dogrulama;
