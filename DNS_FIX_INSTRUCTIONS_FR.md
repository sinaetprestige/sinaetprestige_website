# Correction de la Zone DNS - Instructions pour le Client

## ÉTAPE 1: Vérifier où est enregistré votre domaine

1. Allez sur: https://www.whois.com/
2. Entrez votre nom de domaine (ex: sinaetprestige.com)
3. Cherchez la section **"Registrar"** 
4. Notez chez quel registraire le domaine est actuellement enregistré
   - Exemples: GoDaddy, Namecheap, 1&1, OVH, etc.

## ÉTAPE 2: Accédez à votre registraire de domaine

**Si le domaine est chez OVH:**
1. Allez sur: https://www.ovh.com/manager/
2. Connectez-vous
3. Allez à **Domaines** → **Votre domaine** → **Zone DNS**

**Si le domaine est ailleurs (GoDaddy, Namecheap, etc.):**
1. Connectez-vous à votre compte chez ce registraire
2. Cherchez **DNS Management**, **Nameservers**, ou **DNS Zone**

## ÉTAPE 3: Mettre à jour les Nameservers vers OVH

**Obtenir les nameservers OVH:**
1. Allez dans votre **Hosting OVH** → votre plan hosting
2. Cherchez la section **Nameservers** ou **Serveurs DNS**
3. Vous devriez voir quelque chose comme:
   - `ns1.ovh.net`
   - `ns2.ovh.net`
   - `ns3.ovh.net`

**Mettre à jour chez votre registraire:**
1. Allez dans les paramètres DNS/Nameservers de votre registraire
2. Remplacez les anciens nameservers par les nameservers OVH (ci-dessus)
3. **Cliquez sur Sauvegarder**

## ÉTAPE 4: Attendre la propagation DNS

- La mise à jour peut prendre **24 à 48 heures**
- Pendant ce temps, le site peut être indisponible
- C'est normal, soyez patient

## ÉTAPE 5: Vérifier que c'est correct

1. Allez sur: https://www.nslookup.io/
2. Entrez votre nom de domaine
3. Vérifiez que les **Nameservers** affichés sont bien les nameservers OVH:
   - `ns1.ovh.net`
   - `ns2.ovh.net`
   - `ns3.ovh.net`

✅ Si oui, c'est bon!
❌ Si non, contactez OVH pour plus d'aide

## RÉSUMÉ RAPIDE:

1. ✅ Vérifier où le domaine est enregistré (Whois.com)
2. ✅ Aller chez le registraire du domaine
3. ✅ Trouver les nameservers OVH
4. ✅ Remplacer les anciens nameservers par les OVH
5. ✅ Attendre 24-48h
6. ✅ Vérifier avec Nslookup.io

---

## ⚠️ IMPORTANT

Ne supprimez rien! Juste remplacez les anciens nameservers par les nouveaux.

Si vous avez besoin d'aide, contactez:
- **OVH Support:** https://www.ovh.com/manager/
- **Votre registraire:** (GoDaddy, Namecheap, etc.)
