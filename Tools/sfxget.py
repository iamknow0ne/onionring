# sfxget.py: real recordings for the game. FSD50K (Freesound clips checked by people at Universitat Pompeu Fabra), only the ones their authors gave away as CC0
import json,re,os,sys,csv,subprocess
from concurrent.futures import ThreadPoolExecutor
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dl','snd'); C=json.load(open(D+'/cc0.json')); LAB={}
for s in('dev','eval'):
    for r in csv.DictReader(open(f'{D}/{s}.csv')): LAB[r['fname']]=set(r['labels'].split(','))
BAD=r'synth|8-?bit|electro|game over|robot|alien|sci-?fi|cartoon|laser|lightsab|dubstep|drum machine|snare|hi-?hat|audacity with (white|brown)'
G={ # group: (words in title or tags, words that rule it out, human-checked labels it must carry)
 'clash':(r'sword_clash|sword.*(clash|hit|fight)|knife_slash|knife blades|slice0|swords?\b.*metal|steel_on_steel|crowbar',r'',None),
 'steel':(r'anvil|clang|metal.*(hit|impact|strike|bang|thump)|steel.*(hit|drop|impact|bang)|\bpan impact|clank|sheet_hitting|leg vise|hammer',r'pneumatic|power hammer|drill|grinder|car\b|spring|door',None),
 'scrape':(r'scrap|sharpen|sheath|drawing a sword|machette|unsheath|knife slide|slice\d',r'chair|cello|ice|snow|car\b|fork|plastic',None),
 'chain':(r'\bchain|armou?r|chainmail|keys\b|cutlery|metal.*(rattle|shake|jingle)',r'keyboard|piano|car\b|bike|bicycle|saw|key ?press|typing|computer',None),
 'whoosh':(r'swosh|swoosh|whoosh|woosh|swish|sword (movement|swing|swipe)|stick cutting|yarstick|\bwhip|swing',r'simple swoosh|bird|door|bpm|playground|transition made|raven',None),
 'gore':(r'crunching bones|bones? (crack|break|slow)|squish|splat|squelch|knife stab|slic(e|ing)|chop|vegetable|carrot|celery|leek|mushroom|aubergine|melon|champignon|snijden|hakken|pickle|cucumber|meat|gore|flesh|guts|mud\b|vomit',r'wood|gunshot|sizzl|bakk|fry|cook|pork chop|metal',None),
 'tear':(r'tearing (cotton|canvas|cloth)|ripping ?cloth|tear.*canvas|velcro|rip.*(cloth|pants)|tearing noise|duct tape',r'paper',None),
 'cloth':(r'cloth|fabric|leather|\bcape|\bflag|canvas|jacket|\bcoat|bedsheet|blanket|curtain|backpack|\bbelt|flap',r'dryer|zip|slap|washing|tearing|conveyor|kitten',None),
 'bow':(r'longbow|archery|arrow (loose|hit|fly)|arrows|compound ?bow|crossbow|\barrow-',r'pen|draw(ing)? an',None),
 'snow':(r'\bsnow',r'mobile|board|plow|cone|storm',None),
 'steps':(r'footstep|foot steps|walking on|walk on|running on|steps|pasos|pisadas|jump|landing|parkour|scuff',r'heels|stairs|stairway|metal|slipper|sneakers|barefoot|escalator|bird|\bsnow|hallway|corridor|water|women',None),
 'horse':(r'horse|hoof|gallop|whinny|neigh|ponies|saddle|carriage',r'chestnut|bird|eating|horseshoe',None),
 'voice':(r'grunt|\bpain\b|death|dying|groan|moan|\byell|scream|battle cry|agony|\bhurt|exert|shout|warcry|to war',r'girl|woman|female|child|kid|\bboy|baby|goat|sex|orgasm|laugh|toilet|crowd|tap |explosion|engine|glass|bird|cat|cow|pig|dog|gun|anvil|door|gate|alarm|music|guitar|siren|stadium|rhino|rat|fuck|college|puppet|robot|protest',None),
 'breath':(r'breath|gasp|exhal|inhal|pant(ing)?\b|sigh|gulp|swallow|drinking|cork',r'dog|cat|train|snor|girl|woman|female|machine|horse',None),
 'beast':(r'growl|roar|snarl|lion|tiger|bear\b|monster|zombie|creature|howler|beast|dinosaur|demon|howl|wolf|wolves|rhinoc|bull\b|cow - |pig - |camel|seal\b|elephant|pig ',r'motor|engine|plane|car\b|fire|crowd|wind|waterfall|niagara|laugh|thunder|music|stadium|siren|train|harbor|guitar',None),
 'bird':(r'\bcrow\b|crows|raven|corvo|\bowl\b|vulture|wings|flutter|\brook\b|magpie|jackdaw|hawk|eagle',r'crowd|rooster|cock|guitar|bell|traffic|motor',None),
 'fire':(r'\bfire|flame|bonfire|campfire|fuego|torch|match|furnace|crackl|ignit|burning',r'firework|firecracker|gun|cannon|alarm|truck|engine|place$|paper|vinyl|stove|zippo|cooker|leaves|firefl|fireman|wax|radio|lighter',None),
 'wind':(r'\bwind\b|wind\d|windy|blizzard|\bgust|viento|tormenta',r'chime|turbine|instrument|helicopter|window|traffic|car\b|train|flute|winder|windmill|plane|vacuum|bird|boat',None),
 'thunder':(r'thunder|lightning',r'dance|bird|car\b|rain on',None),
 'rain':(r'\brain\b|rainfall|drizzle',r'thunder|car\b|umbrella|window|traffic|walk|bird|gutter|tent|metal|drain|stick',None),
 'forest':(r'forest|woods|winter|night ambien|swamp|marsh|frogs|cicad|cricket|dawn',r'music|guitar|car\b|train|foot|snowboard|city|traffic|impulse|rain|cricket bat',None),
 'water':(r'splash|plunge|wade|wading|paddle|head dunk|emptying a bucket|lake|waves|stream|river|brook|drip',r'toilet|sink|cymbal|pool|shower|tap|crash|traffic|bird',None),
 'ice':(r'\bice\b|frozen|icicle|glacier',r'cream|skat|hockey|fridge|dispens|glass|drink|vendor|soda|piano|car\b',None),
 'wood':(r'wood.*(break|crack|snap|split|smash|chop)|chop.*wood|branch|twig|timber|log split|tree.*(fall|split|break)|clatter wood|crate|plank|wood panel|splittingwood|stick snap|kindling|barrel',r'bird|wind|knock',None),
 'thunk':(r'hit - wooden|wood knocking|steel on wood|wooden.*(hit|impact)|wood.*(hit|impact|thud)|wood pat|knocks',r'door|spoon',None),
 'creak':(r'creak|hinge|rope|wooden (box|chest)|latch|\bchest\b|drawer|gate',r'bird|cricket|freight|chair|stairs|skip|breath',None),
 'stone':(r'\brocks?\b|\bstones?\b|rubble|\bbrick|debris|landslide|gravel|boulder|pebble|concrete.*(hit|slam|scrap)|cement|coal',r'music|guitar|organ|bird|foot|walk|bike|bicycle|car\b|water|ghost|river|bath|roll n|rock n|band|curling|running|run\b|rolling stones|boots|train',None),
 'pot':(r'pottery|ceramic|plate.*(break|smash|shatter)|(smash|shatter|break).*(plate|glass|vase|bottle|mug)|glass.*(break|smash|shatter)|terracotta|flower ?pot|vase',r'sink|car\b|window|piano',None),
 'thud':(r'\bthud|thump|body ?fall|hitting the ground|matress|fist|punch|slam-|bodyfall|drop.*(bag|heavy)|heavy.*drop|hand 1|hand 2|hit 1|collaps|fall(ing)? (down|over)',r'heart|music|door|plastic|water|hole|train|paper|leaves|asleep',None),
 'boom':(r'explosion|\bboom|cannon|blast|big impact|quarry',r'firework|sci|space|anime|energy|music|beatbox|box|audacity|white noise|bounce|bass',None),
 'bell':(r'church bell|bell.*(toll|strike|tower|cathedral)|cathedral|mourezebells|gong|metal bell|big bell|tibetan|singing bowl|temple bell',r'bike|bicycle|door|cat|cow|reception|traffic',None),
 'horn':(r'f horn - sustain|tuba|trombone|shofar|conch|war horn|didg|bugle|alphorn|foghorn|vuvuzela|ox horn|hunting horn',r'traffic|car\b|auto|truck|child',None),
 'glint':(r'coin|jingle|wind chimes? - single|chime tube|triangle|bell tree|finger cymbal|glockenspiel|small bell',r'slot|arcade|alarm|clock|door|phone|train|mario|loop|laundry|vending',None),
 'zap':(r'electric.*(spark|arc|zap|shock)|\bspark|tesla|welding|\bhiss|steam|sizzl|fizz',r'cat|kitten|sparkl|plug|snake|firework|train|coffee|bacon|espresso',None)}
CAP=dict(steel=70,scrape=45,chain=45,whoosh=90,gore=70,tear=25,cloth=45,steps=90,voice=100,breath=40,beast=110,bird=35,fire=55,wind=50,thunder=45,rain=20,forest=35,water=55,ice=30,wood=75,creak=45,stone=65,pot=40,thud=55,boom=28,bell=35,horn=25,glint=28,zap=28) # about 1500 clips
def pick():
    M={}
    for g,(a,b,l) in G.items():
        L=[]
        for i,v in C.items():
            t=v['title'].lower()+' '+' '.join(v['tags']).lower()
            if re.search(a,t) and not re.search(BAD,t+' '+v['description'].lower()) and not(b and re.search(b,t)): L.append(i)
        L.sort(key=lambda i:-bool(re.search(a,C[i]['title'].lower()))); M[g]=L[:CAP.get(g,200)]
    # a few found by name, and a real orchestra (Versilian Studios Chamber Orchestra 2, one note at a time) for the music
    M['more']='144493 144494 144495 396240 190580 318079 317478 376837 400900 265034 380941 319206 140776 155920 362249 362253 335176 48248 235754 235755 220058 26244 391446 320247 252242 411148 365037 164472'.split()
    O=dict(cello=r'^Cello Section',violin=r'^Violin Section',viola=r'^Viola Section',horn_=r'^F Horn',tuba=r'^Tuba',bone=r'^OldTrombone.*Sustain|^Tenor Trombone.*sustain',timp=r'^Timpani',harp=r'^Harp',organ=r'^Organ',solo=r'^Solo Violin.*(sus|arco)',chime=r'^(Bell Tree|Windchimes)')
    for g,a in O.items(): M['orc_'+g]=[i for i,v in C.items() if v['uploader']=='Samulis' and re.search(a,v['title'])][:dict(violin=50,cello=60,organ=24,bone=30,solo=20,tuba=20).get(g,40)]
    return M
if __name__=='__main__':
    M=pick(); json.dump(M,open(D+'/groups.json','w')); U=sorted({i for L in M.values() for i in L}); print({g:len(L) for g,L in M.items()},'all',len(U)); os.makedirs(D+'/wav',exist_ok=True)
    if len(sys.argv)>1:
        def get(i):
            p=f'{D}/wav/{i}.wav'
            if os.path.exists(p) and os.path.getsize(p)>1000: return 0
            r=subprocess.run(['curl','-sLf','--retry','4','--retry-delay','3','-o',p+'.t',f"https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/{C[i]['set']}/{i}.wav"]).returncode
            if r==0: os.rename(p+'.t',p)
            return r
        with ThreadPoolExecutor(8) as ex: R=list(ex.map(get,U))
        print('failed',sum(1 for r in R if r)); print('GOT')
